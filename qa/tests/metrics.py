import ctypes as c
from functools import lru_cache
lib=c.CDLL('libpangocairo-1.0.so.0')
P,I,S=c.c_void_p,c.c_int,c.c_char_p
def fn(n,r,*args):
 f=getattr(lib,'pango_'+n);f.restype=r;f.argtypes=args;return f
ctx=fn('font_map_create_context',P,P)(fn('cairo_font_map_get_default',P)())
layout=fn('layout_new',P,P)(ctx)
class ImageFont:
 @staticmethod
 @lru_cache(None)
 def truetype(path,size):
  font=fn('font_description_from_string',P,S)(('DejaVu Sans %dpx'%size).encode())
  class Font:
   @staticmethod
   @lru_cache(None)
   def getbbox(s):
    fn('layout_set_font_description',None,P,P)(layout,font)
    fn('layout_set_text',None,P,S,I)(layout,s.encode(),-1)
    box=(I*4)()
    fn('layout_get_pixel_extents',None,P,P,P)(layout,box,None)
    a,b,w,h=box
    return a,b,a+w,b+h
  return Font
