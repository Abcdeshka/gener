from profiles import constant, ramp, spike, soak

PROFILES = {
    "constant": constant.run,
    "ramp":     ramp.run,
    "spike":    spike.run,
    "soak":     soak.run,
}
