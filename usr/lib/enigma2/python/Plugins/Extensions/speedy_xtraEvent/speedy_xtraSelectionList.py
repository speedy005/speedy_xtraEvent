# -*- coding: utf-8 -*-

# "SelectionList" edited by digiteng...
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
from Components.MenuList import MenuList
from enigma import eListboxPythonMultiContent, gFont, RT_HALIGN_LEFT, RT_VALIGN_CENTER
from Tools.LoadPixmap import LoadPixmap
import skin

selectiononpng = LoadPixmap(cached=True, path = _sxe.resource("pic/icons/lock_on.png"))
selectionoffpng = LoadPixmap(cached=True, path = _sxe.resource("pic/icons/lock_off.png"))

def speedy_xtraSelectionEntryComponent(description, value, index, selected):
	dx, dy, dw, dh = getattr(skin, "parameters", {}).get("speedy_xtraSelectionListDescr", tuple(_sxe.px(i) for i in (50, 1, 675, 40)))
	res = [
		(description, value, index, selected),
		(eListboxPythonMultiContent.TYPE_TEXT, dx, dy, dw, dh, 0, RT_HALIGN_LEFT | RT_VALIGN_CENTER, description)
	]
	if selected:
		ix, iy, iw, ih = getattr(skin, "parameters", {}).get("speedy_xtraSelectionListLock", tuple(_sxe.px(i) for i in (4, 1, 40, 40)))
		res.append((eListboxPythonMultiContent.TYPE_PIXMAP_ALPHABLEND, ix, iy, iw, ih, selectiononpng))
	else:
		ix, iy, iw, ih = getattr(skin, "parameters", {}).get("speedy_xtraSelectionListLockOff", tuple(_sxe.px(i) for i in (4, 1, 40, 40)))
		res.append((eListboxPythonMultiContent.TYPE_PIXMAP_ALPHABLEND, ix, iy, iw, ih, selectionoffpng))
	return res


class speedy_xtraSelectionList(MenuList):
	def __init__(self, list=None, enableWrapAround=False):
		MenuList.__init__(self, list or [], enableWrapAround, content=eListboxPythonMultiContent)
		font = getattr(skin, "fonts", {}).get("speedy_xtraSelectionList", ("Regular", _sxe.px(23), _sxe.px(42)))
		v = _sxe.text_style('menu')
		face, size, _ = _sxe.styled_font(v, font[1], font[2]) if v else font
		self.l.setFont(0, gFont(face, size))
		self.l.setItemHeight(font[2])

	def addSelection(self, description, value, index, selected=True):
		self.list.append(speedy_xtraSelectionEntryComponent(description, value, index, selected))
		self.setList(self.list)

	def toggleSelection(self):
		if len(self.list) > 0:
			idx = self.getSelectedIndex()
			item = self.list[idx][0]
			self.list[idx] = speedy_xtraSelectionEntryComponent(item[0], item[1], item[2], not item[3])
			self.setList(self.list)
			self.moveToIndex(idx)

	def getSelectionsList(self):
		return [(item[0][0], item[0][1], item[0][2]) for item in self.list if item[0][3]]

	def toggleAllSelection(self):
		if not self.list:
			return
		current = self.getSelectedIndex()
		for idx, item in enumerate(self.list):
			item = self.list[idx][0]
			self.list[idx] = speedy_xtraSelectionEntryComponent(item[0], item[1], item[2], not item[3])
		self.setList(self.list)
		self.moveToIndex(current)

	def sort(self, sortType=False, flag=False):
		# sorting by sortType:
		# 0 - description
		# 1 - value
		# 2 - index
		# 3 - selected
		self.list.sort(key=lambda x: x[0][sortType], reverse=flag)
		self.setList(self.list)
