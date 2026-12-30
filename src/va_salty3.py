# chen vao va_des.py: SaltySD xoa vung nho chung (cleanAppData, memset tu +4) sau khi game da ghi khoi FPS -> ghi lai dau nhan dien
p = '/mnt/c/port/tools/lsfg/ports/des/va_des.py'
t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
moc = "    ('    if (last) {\\n', '    if (!with_lsfg(b, now, hz) && last) {\\n'),\n"
moi = r'''    ('    if (!b)\n        return;\n    const u64 now',
     '    if (!b)\n        return;\n'
     '    if (b->magic != MAGIC) {    /* (SaltyNX clears the page when it sees one application go and another come, after our start) */\n'
     '        static u32 again;\n        b->expected_buffers = -1;\n        b->api = 3;\n        b->magic = MAGIC;\n'
     '        if (again++ < 5)\n            nx_log("saltynx: the block had been cleared: written again (at %#x)\\n", (unsigned)((uintptr_t)b & 0xFFF));\n    }\n'
     '    const u64 now'),
'''
if 'had been cleared' not in t:
    assert t.count(moc) == 1, t.count(moc)
    open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(moc, moc + moi))
print('ok')
