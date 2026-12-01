VERSION 1.0 CLASS
BEGIN
  MultiUse = -1
END
Attribute VB_Name = "CampusEvents"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = False
Attribute VB_Exposed = False
' Campus Beamer: PowerPoint slideshow event bridge.
' Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
' SPDX-License-Identifier: GPL-3.0-or-later
Option Explicit

Public WithEvents App As PowerPoint.Application

Private Sub App_SlideShowBegin(ByVal Wn As PowerPoint.SlideShowWindow)
    CampusOnBegin Wn
End Sub

Private Sub App_SlideShowNextSlide(ByVal Wn As PowerPoint.SlideShowWindow)
    CampusOnNextSlide Wn
End Sub

Private Sub App_SlideShowEnd(ByVal Pres As PowerPoint.Presentation)
    CampusOnEnd Pres
End Sub
