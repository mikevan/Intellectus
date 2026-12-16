def inputs(world, option, signal, cut):
    notice = "normal"
    if world == "lost" and option == "execute":
        notice = "lost"
    if world == "false" and option == "refuse":
        notice = "false"
    return dict(signal=signal, notice=notice, cut=cut)
