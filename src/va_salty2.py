# chen vao va_des.py: forwarder chi cho tien trinh 1 phien cong (libnx dung cho sm:) -> noi 0x10801. Nang han, khong duoc thi nha sm: mot luc.
p = '/mnt/c/port/tools/lsfg/ports/des/va_des.py'
t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
moi = r'''    ('static void open_port(bool quiet)\n{\n    Service salty = {0};',
     '/* The forwarder gives the process one port session, which libnx keeps for "sm:" (0x10801 is then our own limit, not\n'
     ' * SaltyNX\'s: Dead Space\'s port measured it). The limit is raised, else "sm:" is let go for the time of the call. */\n'
     'static bool sessions_left(Handle limit)\n{\n    s64 now = 0, most = 0;\n'
     '    if (R_FAILED(svcGetResourceLimitCurrentValue(&now, limit, LimitableResource_Sessions)) ||\n'
     '        R_FAILED(svcGetResourceLimitLimitValue(&most, limit, LimitableResource_Sessions)))\n        return true;\n'
     '    return now < most;\n}\n\n'
     'static bool make_room(bool may_close_sm)\n{\n    u64 raw = 0;\n'
     '    if (R_FAILED(svcGetInfo(&raw, InfoType_ResourceLimit, INVALID_HANDLE, 0)))\n        return false;\n'
     '    const Handle limit = (Handle)raw;\n    bool closed = false;\n'
     '    if (!sessions_left(limit) && envIsSyscallHinted(0x7E)) {\n        s64 most = 0;\n'
     '        svcGetResourceLimitLimitValue(&most, limit, LimitableResource_Sessions);\n'
     '        const Result rc = svcSetResourceLimitLimitValue(limit, LimitableResource_Sessions, (u64)most + 4);\n'
     '        nx_log("saltynx: port sessions of the process: %d allowed, %d now (%#x)\\n", (int)most, (int)most + 4, rc);\n    }\n'
     '    if (!sessions_left(limit) && may_close_sm) {\n        smExit();\n        if (sessions_left(limit)) {\n            closed = true;\n'
     '            nx_log("saltynx: sm: let go for its session\\n");\n        } else {\n            smInitialize();\n        }\n    }\n'
     '    svcCloseHandle(limit);\n    return closed;\n}\n\n'
     'static void open_port_now(bool quiet);\nstatic void open_port(bool quiet)\n{\n'
     '    const bool closed = make_room(!quiet);      /* (at the start only: no other thread asks sm: for a service yet) */\n'
     '    open_port_now(quiet);\n    if (closed)\n        smInitialize();\n}\n\n'
     'static void open_port_now(bool quiet)\n{\n    Service salty = {0};'),
'''
moc = "    ('    if (last) {\\n', '    if (!with_lsfg(b, now, hz) && last) {\\n'),\n"
if 'make_room' not in t:
    assert t.count(moc) == 1, t.count(moc)
    open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(moc, moc + moi))
print('ok')
