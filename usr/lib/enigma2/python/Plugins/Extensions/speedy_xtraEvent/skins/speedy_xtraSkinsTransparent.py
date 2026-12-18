# -*- coding: utf-8 -*-
# Based on the v7.1 layouts by digiteng, kitte888 and mnasr.
from Plugins.Extensions.speedy_xtraEvent import compat as _compat
from Components.config import config as _config
def _read(name):
    with open(_compat.resource("skins/" + name + ".xml"), "r") as stream:
        color = getattr(getattr(getattr(_config.plugins, "speedy_xtraEvent", None), "skinSelectColor", None), "value", "#3478c1")
        return stream.read().format(color, "#001c202b", _compat.ROOT)

def screen_xml(key):
    return _read(key + 'Transparent')
