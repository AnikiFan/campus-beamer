Attribute VB_Name = "CampusNavigation"
' Campus Beamer: optional in-presentation search and navigation.
' Copyright (C) 2026 Xiao Fan <xiaofan140@gmail.com>
' SPDX-License-Identifier: GPL-3.0-or-later
Option Explicit

Private Const GROUP_SHAPE As Long = 6
Private Const TRI_TRUE As Long = -1
Private Const TRI_FALSE As Long = 0

Private mEvents As CampusEvents
Private mPresentation As PowerPoint.Presentation
Private mWindow As PowerPoint.SlideShowWindow
Private mHistory As Collection
Private mPosition As Long
Private mMoving As Boolean
Private mPendingTarget As Long
Private mPendingSource As Long
Private mLastQuery As String

' Run from the macro dialog to attach events before starting the slide show.
' A PPTM does not run Auto_Open on opening; no automatic execution is assumed.
Public Sub CampusStart()
    Dim pres As PowerPoint.Presentation
    Dim wn As PowerPoint.SlideShowWindow
    On Error GoTo Done
    Set pres = Application.ActivePresentation
    AttachPresentation pres
    Set wn = FindShow(pres)
    If wn Is Nothing Then Set wn = pres.SlideShowSettings.Run
    Set mWindow = wn
    ObserveWindow wn
Done:
End Sub

' The PPTM cover emblem can call this immediately after the show starts.
' Footer actions also attach lazily, but cannot reconstruct earlier visits.
Public Sub CampusEnable(ByVal clickedShape As Object)
    Dim wn As PowerPoint.SlideShowWindow
    Set wn = ShowForShape(clickedShape)
End Sub

Public Sub CampusOverview(ByVal clickedShape As Object)
    Dim wn As PowerPoint.SlideShowWindow
    On Error GoTo Done
    Set wn = ShowForShape(clickedShape)
    If Not wn Is Nothing Then wn.SlideNavigation.Visible = True
Done:
End Sub

Public Sub CampusFullScreen(ByVal clickedShape As Object)
    Dim pres As PowerPoint.Presentation
    Dim wn As PowerPoint.SlideShowWindow
    Dim pageNumber As Long, originalType As PpSlideShowType
    Dim restoreType As Boolean
    On Error GoTo Done
    Set pres = ShapePresentation(clickedShape)
    If pres Is Nothing Then Exit Sub
    Set wn = FindShow(pres)
    If wn Is Nothing Then
        pageNumber = Application.ActiveWindow.View.Slide.SlideIndex
    Else
        If wn.IsFullScreen Then Exit Sub
        pageNumber = wn.View.Slide.SlideIndex
    End If
    originalType = pres.SlideShowSettings.ShowType
    restoreType = True
    pres.SlideShowSettings.ShowType = ppShowTypeSpeaker
    If Not wn Is Nothing Then wn.View.Exit
    Set wn = pres.SlideShowSettings.Run
    wn.View.GotoSlide pageNumber
Done:
    On Error Resume Next
    If restoreType Then pres.SlideShowSettings.ShowType = originalType
End Sub

Public Sub CampusBack(ByVal clickedShape As Object)
    MoveHistory clickedShape, -1
End Sub

Public Sub CampusForward(ByVal clickedShape As Object)
    MoveHistory clickedShape, 1
End Sub

Public Sub CampusSearch(ByVal clickedShape As Object)
    Dim wn As PowerPoint.SlideShowWindow
    Dim query As String
    Dim offset As Long, pageNumber As Long, pageCount As Long
    Dim target As PowerPoint.Slide
    On Error GoTo Done
    Set wn = ShowForShape(clickedShape)
    If wn Is Nothing Then Exit Sub
    query = InputBox("Find text on slides. Repeat the same search for the next matching slide.", _
                     "Campus Beamer search", mLastQuery)
    If Len(query) = 0 Then Exit Sub
    mLastQuery = query
    pageCount = mPresentation.Slides.Count
    For offset = 1 To pageCount
        pageNumber = ((wn.View.Slide.SlideIndex - 1 + offset) Mod pageCount) + 1
        Set target = mPresentation.Slides(pageNumber)
        If ShapesContain(target.Shapes, query) Then
            NavigateTo target, 0
            Exit Sub
        End If
    Next offset
    MsgBox "No matching slide was found.", vbInformation, "Campus Beamer search"
Done:
End Sub

Private Function ShapesContain(ByVal shapes As Object, ByVal query As String) As Boolean
    Dim shape As PowerPoint.Shape
    Dim row As Long, column As Long
    On Error GoTo Done
    For Each shape In shapes
        If shape.Type = GROUP_SHAPE Then
            If ShapesContain(shape.GroupItems, query) Then
                ShapesContain = True
                Exit Function
            End If
        ElseIf shape.HasTextFrame = TRI_TRUE Then
            If InStr(1, shape.TextFrame.TextRange.Text, query, vbTextCompare) > 0 Then
                ShapesContain = True
                Exit Function
            End If
        End If
        If shape.HasTable = TRI_TRUE Then
            For row = 1 To shape.Table.Rows.Count
                For column = 1 To shape.Table.Columns.Count
                    If InStr(1, shape.Table.Cell(row, column).Shape.TextFrame.TextRange.Text, _
                             query, vbTextCompare) > 0 Then
                        ShapesContain = True
                        Exit Function
                    End If
                Next column
            Next row
        End If
    Next shape
Done:
End Function

Private Sub MoveHistory(ByVal clickedShape As Object, ByVal direction As Long)
    Dim wn As PowerPoint.SlideShowWindow
    Dim target As PowerPoint.Slide
    Dim position As Long
    On Error GoTo Done
    Set wn = ShowForShape(clickedShape)
    If wn Is Nothing Then Exit Sub
    position = mPosition + direction
    Do While position >= 1 And position <= mHistory.Count
        Set target = SlideByID(CLng(mHistory(position)))
        If Not target Is Nothing Then
            NavigateTo target, position
            Exit Sub
        End If
        position = position + direction
    Loop
Done:
End Sub

Private Sub NavigateTo(ByVal target As PowerPoint.Slide, ByVal historyPosition As Long)
    On Error GoTo Failed
    If mWindow.View.Slide.SlideID = target.SlideID Then Exit Sub
    mPendingSource = mWindow.View.Slide.SlideID
    mPendingTarget = target.SlideID
    mMoving = True
    ' Synchronous transition events are ignored. Pending IDs also guard events
    ' delivered after GotoSlide returns, without creating duplicate visits.
    mWindow.View.GotoSlide target.SlideIndex, TRI_FALSE
    If historyPosition > 0 Then
        mPosition = historyPosition
    Else
        RecordVisit target.SlideID
    End If
    mMoving = False
    Exit Sub
Failed:
    mMoving = False
    mPendingSource = 0
    mPendingTarget = 0
End Sub

Private Function SlideByID(ByVal slideID As Long) As PowerPoint.Slide
    On Error Resume Next
    Set SlideByID = mPresentation.Slides.FindBySlideID(slideID)
    On Error GoTo 0
End Function

Private Function FindShow(ByVal pres As PowerPoint.Presentation) As PowerPoint.SlideShowWindow
    Dim wn As PowerPoint.SlideShowWindow
    For Each wn In Application.SlideShowWindows
        If wn.Presentation Is pres Then
            Set FindShow = wn
            Exit Function
        End If
    Next wn
End Function

Private Function ShapePresentation(ByVal clickedShape As Object) As PowerPoint.Presentation
    Dim owner As Object
    Dim depth As Long
    On Error GoTo Done
    Set owner = clickedShape
    ' Grouped controls can have one or more intermediate owners.
    For depth = 1 To 16
        If TypeOf owner Is PowerPoint.Presentation Then
            Set ShapePresentation = owner
            Exit Function
        End If
        Set owner = owner.Parent
    Next depth
Done:
End Function

Private Function ShowForShape(ByVal clickedShape As Object) As PowerPoint.SlideShowWindow
    Dim pres As PowerPoint.Presentation
    Dim wn As PowerPoint.SlideShowWindow
    On Error GoTo Done
    Set pres = ShapePresentation(clickedShape)
    If pres Is Nothing Then Exit Function
    Set wn = FindShow(pres)
    If wn Is Nothing Then Exit Function
    AttachPresentation pres
    If mWindow Is Nothing Then
        Set mWindow = wn
    ElseIf Not mWindow Is wn Then
        ResetHistory
        Set mWindow = wn
    End If
    ObserveWindow wn, True
    Set ShowForShape = wn
Done:
End Function

Private Sub AttachPresentation(ByVal pres As PowerPoint.Presentation)
    If mEvents Is Nothing Then
        Set mEvents = New CampusEvents
        Set mEvents.App = Application
    End If
    If mPresentation Is Nothing Then
        Set mPresentation = pres
        ResetHistory
    ElseIf Not mPresentation Is pres Then
        Set mPresentation = pres
        Set mWindow = Nothing
        mLastQuery = vbNullString
        ResetHistory
    End If
End Sub

Private Sub ResetHistory()
    Set mHistory = New Collection
    mPosition = 0
    mPendingSource = 0
    mPendingTarget = 0
    mMoving = False
End Sub

Private Sub RecordVisit(ByVal slideID As Long)
    If mHistory Is Nothing Then Set mHistory = New Collection
    If mPosition > 0 Then
        If CLng(mHistory(mPosition)) = slideID Then Exit Sub
    End If
    ' Visiting a new page after Back abandons the old forward branch.
    Do While mHistory.Count > mPosition
        mHistory.Remove mHistory.Count
    Loop
    mHistory.Add slideID
    mPosition = mHistory.Count
End Sub

Private Sub ObserveWindow(ByVal wn As PowerPoint.SlideShowWindow, _
                          Optional ByVal confirmedCurrent As Boolean = False)
    Dim slideID As Long
    On Error GoTo Done
    If mPresentation Is Nothing Then Exit Sub
    If Not wn.Presentation Is mPresentation Then Exit Sub
    If mMoving Then Exit Sub
    slideID = wn.View.Slide.SlideID
    If mPendingTarget <> 0 Then
        If slideID = mPendingSource And Not confirmedCurrent Then Exit Sub
        If slideID = mPendingTarget Then
            mPendingTarget = 0
            mPendingSource = 0
            Exit Sub
        End If
        mPendingTarget = 0
        mPendingSource = 0
    End If
    RecordVisit slideID
Done:
End Sub

' Event bridge. NextSlide occurs BEFORE a transition, so record the actually
' exposed slide rather than guessing an index + 1 (hyperlinks can jump).
' The next event or footer click reconciles the current arrival as well.
Public Sub CampusOnNextSlide(ByVal wn As PowerPoint.SlideShowWindow)
    ObserveWindow wn
End Sub

Public Sub CampusOnBegin(ByVal wn As PowerPoint.SlideShowWindow)
    On Error GoTo Done
    If mPresentation Is Nothing Then Exit Sub
    If Not wn.Presentation Is mPresentation Then Exit Sub
    ResetHistory
    Set mWindow = wn
    ObserveWindow wn
Done:
End Sub

Public Sub CampusOnEnd(ByVal pres As PowerPoint.Presentation)
    On Error GoTo Done
    If mPresentation Is Nothing Then Exit Sub
    If Not pres Is mPresentation Then Exit Sub
    Set mWindow = Nothing
    ResetHistory
Done:
End Sub
