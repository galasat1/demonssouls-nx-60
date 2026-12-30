/* ff_static.c -- bang ham FFmpeg gan thang vao game (Switch khong co dlopen). Me 26/12/2026.
 * Thu tu cac truong phai dung nhu PS3FFmpeg trong ps3recomp/libs/codec/ffmpeg_runtime.h: struct duoc chep lai nguyen o day. */
#include <libavcodec/avcodec.h>
#include <libavutil/avutil.h>
#include <libavutil/frame.h>
#include <libavutil/log.h>

typedef struct PS3FFmpeg {
    unsigned (*avcodec_version)(void);
    const AVCodec* (*avcodec_find_decoder)(enum AVCodecID id);
    AVCodecContext* (*avcodec_alloc_context3)(const AVCodec* codec);
    int  (*avcodec_open2)(AVCodecContext* ctx, const AVCodec* codec, AVDictionary** opts);
    void (*avcodec_free_context)(AVCodecContext** ctx);
    int  (*avcodec_send_packet)(AVCodecContext* ctx, const AVPacket* pkt);
    int  (*avcodec_receive_frame)(AVCodecContext* ctx, AVFrame* frame);
    void (*avcodec_flush_buffers)(AVCodecContext* ctx);
    AVPacket* (*av_packet_alloc)(void);
    void (*av_packet_free)(AVPacket** pkt);
    AVCodecParserContext* (*av_parser_init)(int codec_id);
    int  (*av_parser_parse2)(AVCodecParserContext* s, AVCodecContext* ctx, uint8_t** out, int* out_size,
                             const uint8_t* buf, int buf_size, int64_t pts, int64_t dts, int64_t pos);
    void (*av_parser_close)(AVCodecParserContext* s);
    unsigned (*avutil_version)(void);
    AVFrame* (*av_frame_alloc)(void);
    void (*av_frame_free)(AVFrame** frame);
    void (*av_frame_unref)(AVFrame* frame);
    void (*av_log_set_level)(int level);
} PS3FFmpeg;

void ps3_ffmpeg_static(PS3FFmpeg* t);
void ps3_ffmpeg_static(PS3FFmpeg* t)
{
    *t = (PS3FFmpeg){
        avcodec_version, avcodec_find_decoder, avcodec_alloc_context3, avcodec_open2, avcodec_free_context,
        avcodec_send_packet, avcodec_receive_frame, avcodec_flush_buffers, av_packet_alloc, av_packet_free,
        av_parser_init, av_parser_parse2, av_parser_close, avutil_version, av_frame_alloc, av_frame_free,
        av_frame_unref, av_log_set_level,
    };
}
