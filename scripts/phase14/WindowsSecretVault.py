#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""User-bound DPAPI storage for isolated Windows rehearsal credentials."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import sys


class DATA_BLOB(ctypes.Structure):
   _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]


def _blob(data):
   buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
   return DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte))), buffer


def _dpapi(data, protect):
   if sys.platform != "win32":
      raise RuntimeError("Windows DPAPI is available only on native Windows.")
   source, sourceBuffer = _blob(data)
   result = DATA_BLOB()
   api = ctypes.windll.crypt32
   kernel = ctypes.windll.kernel32
   api.CryptProtectData.argtypes = [ctypes.POINTER(DATA_BLOB), wintypes.LPCWSTR,
                                  ctypes.POINTER(DATA_BLOB), ctypes.c_void_p, ctypes.c_void_p,
                                  wintypes.DWORD, ctypes.POINTER(DATA_BLOB)]
   api.CryptProtectData.restype = wintypes.BOOL
   api.CryptUnprotectData.argtypes = [ctypes.POINTER(DATA_BLOB), ctypes.POINTER(wintypes.LPWSTR),
                                     ctypes.POINTER(DATA_BLOB), ctypes.c_void_p, ctypes.c_void_p,
                                     wintypes.DWORD, ctypes.POINTER(DATA_BLOB)]
   api.CryptUnprotectData.restype = wintypes.BOOL
   kernel.LocalFree.argtypes = [ctypes.c_void_p]
   kernel.LocalFree.restype = ctypes.c_void_p
   if protect:
      ok = api.CryptProtectData(ctypes.byref(source), "TaskCompass Phase 1.4 isolated fixture",
                                None, None, None, 1, ctypes.byref(result))
   else:
      ok = api.CryptUnprotectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result))
   if not ok:
      raise ctypes.WinError()
   try:
      return ctypes.string_at(result.pbData, result.cbData)
   finally:
      kernel.LocalFree(result.pbData)


class SecretVault:
   def __init__(self, path, protect=None, unprotect=None):
      self.path = Path(path)
      self._protect = protect or (lambda value: _dpapi(value, True))
      self._unprotect = unprotect or (lambda value: _dpapi(value, False))

   def create(self, values):
      if self.path.exists() or self.path.is_symlink():
         raise RuntimeError("Credential vault already exists; preserve and inspect it.")
      if not values or any(not isinstance(key, str) or not isinstance(value, str) or not value
                           for key, value in values.items()):
         raise ValueError("Credential vault values must be named nonempty strings.")
      raw = (json.dumps(values, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
      encrypted = self._protect(raw)
      with self.path.open("xb") as stream:
         stream.write(encrypted)

   def read(self):
      if self.path.is_symlink() or not self.path.is_file():
         raise RuntimeError("Missing or unsafe encrypted credential vault.")
      raw = self._unprotect(self.path.read_bytes())
      values = json.loads(raw.decode("utf-8"))
      if not isinstance(values, dict) or any(not isinstance(key, str) or not isinstance(value, str)
                                               for key, value in values.items()):
         raise ValueError("Credential vault payload is invalid.")
      return values

