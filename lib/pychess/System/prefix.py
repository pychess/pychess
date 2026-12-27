"""
This module provides some basic functions for accessing pychess datefiles in
system or user space
"""

import os
import sys

################################################################################
# Locate files in system space                                                 #
################################################################################


def _path_is_child_of(parent_path: str, candidate_child_path: str) -> bool:
    real_parent_path = os.path.realpath(parent_path)
    real_candidate_child_path = os.path.realpath(candidate_child_path)
    try:
        return (
            os.path.commonpath([real_parent_path, real_candidate_child_path])
            == real_parent_path
        )
    except ValueError:  # e.g. "Paths don't have the same drive" on Windows
        return False


# Test if we are installed on the system, frozen or are being run from tar/svn
if getattr(sys, "frozen", False):
    _prefix = os.path.join(os.path.dirname(sys.executable), "share", "pychess")
    _installed = True
else:
    home_local = os.path.expanduser("~") + "/.local"
    if _path_is_child_of(sys.prefix, __file__):
        for sub in (
            "share",
            "games",
            "share/games",
            "local/share",
            "local/games",
            "local/share/games",
        ):
            _prefix = os.path.join(sys.prefix, sub, "pychess")
            if os.path.isdir(os.path.join(_prefix, "pieces")):
                _installed = True
                break
        else:
            raise Exception("can't find the pychess data directory")
    elif _path_is_child_of(home_local, __file__):
        _prefix = os.path.join(home_local, "share", "pychess")
        if os.path.isdir(os.path.join(_prefix, "pieces")):
            _installed = True
        else:
            raise Exception("can't find the pychess data directory")
    else:
        _prefix = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
        _installed = False


def addDataPrefix(subpath):
    return os.path.abspath(os.path.join(_prefix, subpath))


def getDataPrefix():
    return _prefix


def isInstalled():
    return _installed


################################################################################
# Locate files in user space                                                   #
################################################################################


def __get_user_dir(xdg_env_var, fallback_dir_path):
    return os.environ.get(
        xdg_env_var, os.path.join(os.path.expanduser("~"), fallback_dir_path)
    )


def get_user_data_dir():
    return __get_user_dir("XDG_DATA_HOME", ".local/share")


def get_user_config_dir():
    return __get_user_dir("XDG_CONFIG_HOME", ".config")


def get_user_cache_dir():
    return __get_user_dir("XDG_CACHE_HOME", ".cache")


def getDocumentsDir():
    """Return the user's Documents folder, falling back to the home folder.

    XDG user directories can be localised or moved, so ask GLib first when it
    is available. Headless tools and tests do not have GLib, so they fall back
    to the conventional ~/Documents, and to $HOME when that does not exist.
    """
    home = os.path.expanduser("~")
    try:
        from gi.repository import GLib

        path = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOCUMENTS)
    except Exception:
        path = None
    if not path:
        path = os.path.join(home, "Documents")
    return path if os.path.isdir(path) else home


def getDefaultAutoSavePath():
    """Return the folder finished games are archived in by default.

    Keep using $HOME when an archive from an older install is already there, so
    an upgrade does not split the history in two. Otherwise use the dedicated
    data folder, which keeps autosaved games out of both $HOME and Documents.
    """
    home = os.path.expanduser("~")
    for name in ("pychess.pgn", "pychess.sqlite"):
        if os.path.isfile(os.path.join(home, name)):
            return home
    return getUserDataPrefix()


pychess = "pychess"


def getUserDataPrefix():
    return os.path.join(get_user_data_dir(), pychess)


def addUserDataPrefix(subpath):
    return os.path.join(getUserDataPrefix(), subpath)


def getEngineDataPrefix():
    return os.path.join(getUserDataPrefix(), "engines")


def addEngineDataPrefix(subpath):
    return os.path.join(getEngineDataPrefix(), subpath)


def getUserConfigPrefix():
    return os.path.join(get_user_config_dir(), pychess)


def addUserConfigPrefix(subpath):
    return os.path.join(getUserConfigPrefix(), subpath)


def getUserCachePrefix():
    return os.path.join(get_user_cache_dir(), pychess)


def addUserCachePrefix(subpath):
    return os.path.join(getUserCachePrefix(), subpath)


for directory in (
    getUserDataPrefix(),
    getEngineDataPrefix(),
    getUserConfigPrefix(),
    getUserCachePrefix(),
):
    if not os.path.isdir(directory):
        os.makedirs(directory, mode=0o700)
