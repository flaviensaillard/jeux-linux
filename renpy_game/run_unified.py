#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import
import os
import sys
import warnings

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get("RENPY_ENGINE_DIR", ROOT)

def path_to_gamedir(basedir, name):
    return os.path.join(ROOT, "game")

def path_to_common(renpy_base):
    for candidate in (os.path.join(ENGINE, "renpy", "common"), os.path.join(ROOT, "renpy", "common")):
        if os.path.isdir(candidate):
            return candidate
    return os.path.join(renpy_base, "renpy", "common")

def path_to_saves(basedir, save_directory=None):
    if not save_directory:
        save_directory = "CorruptedClubUnified-2026"
    return os.path.expanduser("~/.renpy/" + save_directory)

def path_to_renpy_base():
    return ROOT

def path_to_logdir(basedir):
    return ROOT

def predefined_searchpath(commondir):
    import renpy
    sp = [renpy.config.gamedir]
    if commondir and os.path.isdir(commondir):
        sp.append(commondir)
    return sp

def main():
    if ENGINE not in sys.path:
        sys.path.insert(0, ENGINE)
    warnings.simplefilter("ignore", DeprecationWarning)
    import renpy.bootstrap
    renpy.__main__ = sys.modules[__name__]
    renpy.bootstrap.bootstrap(ROOT)

if __name__ == "__main__":
    main()
