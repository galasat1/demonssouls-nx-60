/* dk_lsfg.cpp -- LSFG x2 cho Demon's Souls (Me 25/12/2026), thu vien lsfg_switch (GPL-3.0-or-later).
 *
 * Game ve vao anh rieng (dk_swap_present giao o), hang doi deko3d THU HAI + luong rieng lam het phan con lai:
 * cho o ve xong (fence GPU) -> chuoi LSFG -> xin anh man hinh -> khung sinh (1 nhip) -> xin anh -> khung that (1 nhip).
 * Hang doi cua game khong co compute, khong mat trang thai, khong dung cho man hinh.
 * Chi chen khi game giu khung 2 nhip (30 fps). Khong co lsfg.ini enabled = 1: khong lam gi, port chay y nhu goc. */
#include "dk_lsfg.h"

#include <lsfg_switch.h>
#include <switch.h>

#include <cstdio>
#include <cstdlib>
#include <exception>

extern "C" void nx_log(const char *format, ...) __attribute__((format(printf, 1, 2)));

namespace {

constexpr uint32_t kScreens = 4, kSlots = 4, kChains = 3, kBlits = 8;
constexpr uint32_t kChainMem = 512u << 10, kBlitMem = 16u << 10;
constexpr uint32_t kInv = DkInvalidateFlags_Image | DkInvalidateFlags_L2Cache;

struct Slot {
  const DkImage *real = nullptr;
  DkFence ready{}, done{};
  bool busy = false, fenced = false;   /* busy: giao roi, luong dua hinh chua xong (khoa s_mu); fenced: `done` da ky it nhat mot lan */
  unsigned interval = 2;
  double at = 0;                       /* luc game giao khung, giay */
};
struct Rec {
  DkCmdBuf cb = nullptr;
  uint32_t off = 0, size = 0;
  DkFence fence{};
  bool used = false;
};

DkDevice s_dev;
DkQueue s_q;
DkSwapchain s_sc;
DkMemBlock s_screen_mem, s_cmd_mem;
DkImage s_screen[kScreens];
LswDk *s_gen;
uint32_t s_w, s_h, s_n;
Slot s_slot[kSlots];
Rec s_chain[kChains], s_blit[kBlits];
uint32_t s_chain_at, s_blit_at;
uint32_t s_draw, s_show;               /* o ke tiep cua game / cua luong dua hinh */
Mutex s_mu;
CondVar s_work, s_free;
Thread s_thread;
bool s_running, s_stop, s_broken, s_cut;
uint64_t s_shown;
/* so dem 10 giay */
uint32_t s_c_real, s_c_gen, s_c_behind, s_c_plain;
uint64_t s_c_at;

double now_s() { return double(armTicksToNs(armGetSystemTick())) * 1e-9; }

DkCmdBuf take(Rec *ring, uint32_t n, uint32_t &at) {
  Rec &r = ring[at];
  at = (at + 1) % n;
  if (r.used) dkFenceWait(&r.fence, 2000000000ll);
  r.used = true;
  dkCmdBufClear(r.cb);
  dkCmdBufAddMemory(r.cb, s_cmd_mem, r.off, r.size);
  return r.cb;
}
void send(Rec *ring, uint32_t n, uint32_t at) {   /* at: chi so SAU khi take() */
  Rec &r = ring[(at + n - 1) % n];
  dkQueueSubmitCommands(s_q, dkCmdBufFinishList(r.cb));
  dkQueueSignalFence(s_q, &r.fence, false);
}

void copy(DkCmdBuf c, const DkImage *from, uint32_t fw, uint32_t fh, const DkImage *to, uint32_t tw, uint32_t th) {
  DkImageView a, b;
  dkImageViewDefaults(&a, from);
  dkImageViewDefaults(&b, to);
  const DkImageRect ra = {0, 0, 0, fw, fh, 1}, rb = {0, 0, 0, tw, th, 1};
  dkCmdBufBlitImage(c, &a, &ra, &b, &rb, fw == tw && fh == th ? DkBlitFlag_FilterNearest : DkBlitFlag_FilterLinear, 0);
}

/* Moi luc chi giu mot anh man hinh: xin, chep, dua. */
void show(const DkImage *img, uint32_t w, uint32_t h, unsigned interval) {
  const int i = dkQueueAcquireImage(s_q, s_sc);
  DkCmdBuf c = take(s_blit, kBlits, s_blit_at);
  dkCmdBufBarrier(c, DkBarrier_Full, kInv);
  copy(c, img, w, h, &s_screen[i], s_w, s_h);
  dkCmdBufBarrier(c, DkBarrier_Full, kInv);
  send(s_blit, kBlits, s_blit_at);
  dkSwapchainSetSwapInterval(s_sc, interval);
  dkQueuePresentImage(s_q, s_sc, i);
}

/* Chuoi LSFG tren khung that cua o; true = co khung sinh de dua ra. */
bool chain(const Slot &o, bool behind) {
  if (s_broken || !s_gen || o.interval < 2) {   /* khung ve lai / che do khac: ngoai lich su */
    s_cut = true;
    return false;
  }
  LswPlan p = lsw_schedule(o.at, true, true);
  if (p.reset_history || s_cut) lsw_dk_reset(s_gen);
  s_cut = false;
  if (p.passthrough || !p.update_history) {
    s_cut = true;
    return false;
  }
  const uint32_t gw = lsw_dk_width(s_gen), gh = lsw_dk_height(s_gen);
  if (p.count) lsw_dk_timestamps(s_gen, p.timestamps, 1);
  DkCmdBuf c = take(s_chain, kChains, s_chain_at);
  dkCmdBufBarrier(c, DkBarrier_Full, kInv);
  copy(c, o.real, s_w, s_h, lsw_dk_input(s_gen), gw, gh);
  dkCmdBufBarrier(c, DkBarrier_Full, kInv);
  bool ok = true;
  try {
    lsw_dk_record(s_gen, c);
  } catch (const std::exception &e) {
    nx_log("lsfg: tat, chuoi hong: %s\n", e.what());
    s_broken = true;
    ok = false;
  }
  dkCmdBufBarrier(c, DkBarrier_Full, kInv | DkInvalidateFlags_Shader | DkInvalidateFlags_Descriptors);
  if (!ok) {   /* danh sach do dang: bo, khong gui */
    dkCmdBufClear(c);
    dkCmdBufAddMemory(c, s_cmd_mem, s_chain[(s_chain_at + kChains - 1) % kChains].off, kChainMem);
  }
  send(s_chain, kChains, s_chain_at);
  return ok && p.count && lsw_dk_ready(s_gen) && !behind;
}

void report() {
  const uint64_t t = armGetSystemTick();
  if (!s_c_at) s_c_at = t;
  const double s = double(armTicksToNs(t - s_c_at)) * 1e-9;
  if (s < 10.0) return;
  nx_log("lsfg: %.1f s: %u khung that (%.1f fps), %u khung sinh, %u lan khong kip, %u khung ngoai lich su -> hien thi %.1f fps%s\n",
         s, s_c_real, s_c_real / s, s_c_gen, s_c_behind, s_c_plain, (s_c_real + s_c_gen) / s,
         dkQueueIsInErrorState(s_q) ? " ; HANG DOI GPU HONG" : "");
  s_c_real = s_c_gen = s_c_behind = s_c_plain = 0;
  s_c_at = t;
}

void loop(void *) {
  for (;;) {
    mutexLock(&s_mu);
    while (!s_stop && !s_slot[s_show].busy) condvarWait(&s_work, &s_mu);
    if (!s_slot[s_show].busy) {   /* dung, het viec */
      mutexUnlock(&s_mu);
      return;
    }
    Slot &o = s_slot[s_show];
    const bool behind = s_n > 2 && s_slot[(s_show + 1) % s_n].busy;   /* game da giao them mot khung: bat kip */
    mutexUnlock(&s_mu);

    dkQueueWaitFence(s_q, &o.ready);
    const bool gen = chain(o, behind);
    if (gen) {
      show(lsw_dk_generated(s_gen, 0), lsw_dk_width(s_gen), lsw_dk_height(s_gen), 1);
      __atomic_add_fetch(&s_shown, 1, __ATOMIC_RELAXED);
      s_c_gen++;
    }
    /* 2 nhip cua khung that chia cho hai anh; khong co khung sinh thi giu nguyen nhip cua game */
    show(o.real, s_w, s_h, gen ? o.interval - 1 : o.interval);
    dkQueueSignalFence(s_q, &o.done, true);
    dkQueueFlush(s_q);
    s_c_real++;
    if (behind) s_c_behind++;
    if (o.interval < 2) s_c_plain++;

    mutexLock(&s_mu);
    o.busy = false;
    o.fenced = true;
    s_show = (s_show + 1) % s_n;
    condvarWakeAll(&s_free);
    mutexUnlock(&s_mu);
    report();
  }
}

DkMemBlock block(uint32_t size, uint32_t flags) {
  DkMemBlockMaker m;
  dkMemBlockMakerDefaults(&m, s_dev, (size + DK_MEMBLOCK_ALIGNMENT - 1) & ~uint32_t(DK_MEMBLOCK_ALIGNMENT - 1));
  m.flags = flags;
  return dkMemBlockCreate(&m);
}

void lsw_say(int level, const char *msg) { nx_log("lsfg: %s%s\n", level == 0 ? "LOI " : "", msg); }

void teardown() {
  if (s_q) dkQueueWaitIdle(s_q);
  if (s_sc) dkSwapchainDestroy(s_sc);
  s_sc = nullptr;
  for (Rec &r : s_chain) { if (r.cb) dkCmdBufDestroy(r.cb); r = Rec{}; }
  for (Rec &r : s_blit) { if (r.cb) dkCmdBufDestroy(r.cb); r = Rec{}; }
  if (s_gen) lsw_dk_destroy(s_gen);
  s_gen = nullptr;
  if (s_q) dkQueueDestroy(s_q);
  s_q = nullptr;
  if (s_screen_mem) dkMemBlockDestroy(s_screen_mem);
  if (s_cmd_mem) dkMemBlockDestroy(s_cmd_mem);
  s_screen_mem = s_cmd_mem = nullptr;
}

}  // namespace

extern "C" {

int dkl_wanted(void) {
  static int on = -1;
  if (on < 0) {
    lsw_set_log(lsw_say);
    lsw_set_port_folder("sdmc:/switch/demons-souls");
    if (lsw_load_config("sdmc:/switch/demons-souls/lsfg.ini") != 0) lsw_load_config(nullptr);
    on = lsw_config()->enabled ? 1 : 0;
    nx_log("lsfg: %s\n", on ? "BAT trong ini" : "tat (khong co lsfg.ini hoac enabled = 0)");
  }
  return on;
}

int dkl_start(DkDevice dev, uint32_t w, uint32_t h, DkImage const *const *real, uint32_t n) {
  if (!dkl_wanted() || s_running || n < 2 || n > kSlots) return 0;
  s_dev = dev;
  s_w = w;
  s_h = h;
  s_n = n;
  lsw_set_docked(h > 720);
  char err[256] = {};
  s_gen = lsw_dk_create(dev, w, h, err, sizeof err);
  if (!s_gen) {
    nx_log("lsfg: tat, choi nhu thuong: %s\n", err);
    return 0;
  }
  DkQueueMaker qm;
  dkQueueMakerDefaults(&qm, dev);
  qm.flags = DkQueueFlags_Graphics | DkQueueFlags_Compute | DkQueueFlags_HighPrio | DkQueueFlags_DisableZcull;
  qm.commandMemorySize = 256u << 10;
  qm.flushThreshold = 64u << 10;
  qm.perWarpScratchMemorySize = 64u << 10;
  qm.maxConcurrentComputeJobs = 512;
  s_q = dkQueueCreate(&qm);

  DkImageLayoutMaker lm;
  dkImageLayoutMakerDefaults(&lm, dev);
  lm.flags = DkImageFlags_UsageRender | DkImageFlags_UsagePresent | DkImageFlags_Usage2DEngine;   /* khong nen: dich cua blit */
  lm.format = DkImageFormat_RGBA8_Unorm;
  lm.dimensions[0] = w;
  lm.dimensions[1] = h;
  DkImageLayout l;
  dkImageLayoutInitialize(&l, &lm);
  const uint32_t align = dkImageLayoutGetAlignment(&l);
  const uint32_t size = uint32_t((dkImageLayoutGetSize(&l) + align - 1) / align * align);
  s_screen_mem = block(size * kScreens, DkMemBlockFlags_GpuCached | DkMemBlockFlags_Image);
  s_cmd_mem = block(kChains * kChainMem + kBlits * kBlitMem, DkMemBlockFlags_CpuUncached | DkMemBlockFlags_GpuCached);
  if (s_q && s_screen_mem && s_cmd_mem) {
    DkImage const *list[kScreens];
    for (uint32_t i = 0; i < kScreens; i++) {
      dkImageInitialize(&s_screen[i], &l, s_screen_mem, i * size);
      list[i] = &s_screen[i];
    }
    DkSwapchainMaker sm;
    dkSwapchainMakerDefaults(&sm, dev, nwindowGetDefault(), list, kScreens);
    s_sc = dkSwapchainCreate(&sm);
  }
  bool ok = s_sc != nullptr;
  uint32_t off = 0;
  const auto make = [&](Rec &r, uint32_t bytes) {
    DkCmdBufMaker cm;
    dkCmdBufMakerDefaults(&cm, dev);
    r.cb = dkCmdBufCreate(&cm);
    r.off = off;
    r.size = bytes;
    off += bytes;
    ok = ok && r.cb;
  };
  for (Rec &r : s_chain) make(r, kChainMem);
  for (Rec &r : s_blit) make(r, kBlitMem);
  s_chain_at = s_blit_at = s_draw = s_show = 0;
  for (uint32_t i = 0; i < kSlots; i++) {
    s_slot[i] = Slot{};
    if (i < n) s_slot[i].real = real[i];
  }
  s_stop = false;
  s_cut = true;
  s_c_real = s_c_gen = s_c_behind = s_c_plain = 0;
  s_c_at = 0;
  mutexInit(&s_mu);
  condvarInit(&s_work);
  condvarInit(&s_free);
  Result rc = 0;
  if (ok) {
    /* tren cac luong cua game (59), duoi luong tieng (40): viec nhe, nhung phai dung gio */
    rc = threadCreate(&s_thread, loop, nullptr, nullptr, 0x20000, 44, -2);
    if (R_SUCCEEDED(rc)) {
      if (R_FAILED(svcSetThreadCoreMask(s_thread.handle, -1, 0xF))) svcSetThreadCoreMask(s_thread.handle, -1, 0x7);
      rc = threadStart(&s_thread);
      if (R_FAILED(rc)) threadClose(&s_thread);
    }
  }
  if (!ok || R_FAILED(rc)) {
    nx_log("lsfg: tat, khong du bo nho hoac luong (0x%x)\n", (unsigned)rc);
    teardown();
    return 0;
  }
  s_running = true;
  nx_log("lsfg: san sang, khung sinh %ux%u, man %ux%u, %u o, %u anh man hinh\n", lsw_dk_width(s_gen), lsw_dk_height(s_gen), w, h,
         n, kScreens);
  return 1;
}

/* Hang doi cua game phai nghi truoc khi goi. */
void dkl_stop(void) {
  if (!s_running) return;
  mutexLock(&s_mu);
  s_stop = true;
  condvarWakeAll(&s_work);
  mutexUnlock(&s_mu);
  threadWaitForExit(&s_thread);
  threadClose(&s_thread);
  s_running = false;
  teardown();
}

uint32_t dkl_begin(DkQueue game) {
  Slot &o = s_slot[s_draw];
  mutexLock(&s_mu);
  while (o.busy) condvarWait(&s_free, &s_mu);
  const bool fenced = o.fenced;
  mutexUnlock(&s_mu);
  if (fenced) dkQueueWaitFence(game, &o.done);   /* GPU: anh cu da chep xong moi ve de */
  return s_draw;
}

void dkl_give(DkQueue game, uint32_t slot, unsigned interval) {
  Slot &o = s_slot[slot];
  dkQueueSignalFence(game, &o.ready, true);
  dkQueueFlush(game);
  o.interval = interval;
  o.at = now_s();
  mutexLock(&s_mu);
  o.busy = true;
  s_draw = (slot + 1) % s_n;
  condvarWakeAll(&s_work);
  mutexUnlock(&s_mu);
}

unsigned long long dkl_shown(void) { return __atomic_load_n(&s_shown, __ATOMIC_RELAXED); }

}  // extern "C"
