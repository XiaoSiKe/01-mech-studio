Attribute VB_Name = "BuildMechanism"
Option Explicit
' Import as a module into a new SOLIDWORKS VBA project. Run BuildMechanism.main.
' Writes to a new directory. No auto-run, no replacement of existing output.
Private app As SldWorks.SldWorks
Private doc As SldWorks.ModelDoc2
Private assy As SldWorks.AssemblyDoc
Private sm As SldWorks.SketchManager
Private mu As SldWorks.MathUtility
Private root As String, currentJob As String, partTemplate As String, asmTemplate As String
Private Const productId As String = "@CODE@"
Private Const expectedCount As Long = @COUNT@

Public Sub main()
    On Error GoTo failed
    Set app = Application.SldWorks
    Set mu = app.GetMathUtility
    partTemplate = app.GetUserPreferenceStringValue(swDefaultTemplatePart)
    asmTemplate = app.GetUserPreferenceStringValue(swDefaultTemplateAssembly)
    If Len(partTemplate) = 0 Or Len(asmTemplate) = 0 Then Err.Raise 513, , "Set default part and assembly templates first."
    Dim basePath As String
    basePath = InputBox("Existing local folder, for example C:\Work. A NEW project folder will be created.", productId)
    If Len(basePath) = 0 Then Exit Sub
    If Right$(basePath, 1) <> "\" Then basePath = basePath & "\"
    root = basePath & productId & "_" & Format$(Now, "yyyymmdd_hhnnss")
    MkDir root
    root = root & "\"
    currentJob = "Part features"
@MAKE@
    currentJob = "New assembly"
    Set doc = app.NewDocument(asmTemplate, 0, 0#, 0#)
    If doc Is Nothing Then Err.Raise 514, , "Assembly template could not be opened."
    Set assy = doc
@PLACE@
    currentJob = "Assembly rebuild"
    If Not doc.EditRebuild3 Then Err.Raise 515, , "Rebuild error."
    If assy.GetComponentCount(False) <> expectedCount Then Err.Raise 516, , "Component count mismatch."
    doc.ViewZoomtofit2
    SaveNew root & productId & ".SLDASM"
    currentJob = "Interference scan (assembly already saved)"
    Dim detector As SldWorks.InterferenceDetectionMgr
    Dim count As Long
    Set detector = assy.InterferenceDetectionManager
    detector.TreatCoincidenceAsInterference = False
    count = detector.GetInterferenceCount
    detector.Done
    MsgBox "Assembly: " & root & vbCrLf & "Fixed components: " & expectedCount & vbCrLf & "Static interferences: " & count & vbCrLf & "Inspect references, motion and mates separately.", vbInformation
    Exit Sub
failed:
    Dim message As String
    message = currentJob & " / " & Err.Description & vbCrLf & "Check partial output: " & root
    On Error Resume Next
    If Not sm Is Nothing Then sm.AddToDB = False
    MsgBox message, vbExclamation
End Sub

Private Sub SaveNew(ByVal outPath As String)
    Dim re As Long, rw As Long, ok As Boolean
    If Len(Dir$(outPath)) > 0 Then Err.Raise 517, , "Output exists: " & outPath
    doc.ClearSelection2 True
    ok = doc.Extension.SaveAs(outPath, swSaveAsCurrentVersion, swSaveAsOptions_Silent, Nothing, re, rw)
    If Not ok Or re <> 0 Then Err.Raise 518, , "Save error " & re
    If rw <> 0 Then Debug.Print outPath & " save warning " & rw
End Sub

Private Sub StartPart(ByVal partKey As String)
    currentJob = "Sketch " & partKey
    Dim plane As SldWorks.Feature
    Set doc = app.NewDocument(partTemplate, 0, 0#, 0#)
    If doc Is Nothing Then Err.Raise 519, , "Part template could not be opened."
    Set plane = doc.FirstFeature
    Do While Not plane Is Nothing
        If plane.GetTypeName2 = "RefPlane" Then Exit Do
        Set plane = plane.GetNextFeature
    Loop
    If plane Is Nothing Then Err.Raise 520, , "Standard XY plane missing."
    If Not plane.Select2(False, 0) Then Err.Raise 521, , "Cannot select front plane."
    Set sm = doc.SketchManager
    sm.InsertSketch True
    sm.AddToDB = True
End Sub

Private Sub Seg(ByVal x As Double, ByVal y As Double, ByVal u As Double, ByVal v As Double)
    Dim e As SldWorks.SketchSegment
    Set e = sm.CreateLine(x / 1000#, y / 1000#, 0#, u / 1000#, v / 1000#, 0#)
    If e Is Nothing Then Err.Raise 522, , "Line creation failed."
End Sub

Private Sub Circ(ByVal x As Double, ByVal y As Double, ByVal r As Double)
    Dim e As SldWorks.SketchSegment
    Set e = sm.CreateCircleByRadius(x / 1000#, y / 1000#, 0#, r / 1000#)
    If e Is Nothing Then Err.Raise 523, , "Circle creation failed."
End Sub

Private Sub EndPart(ByVal partKey As String, ByVal thick As Double, ByVal red As Double, ByVal green As Double, ByVal blue As Double)
    currentJob = "Extrude " & partKey
    Dim boss As SldWorks.Feature, props As Variant, sketch As SldWorks.Sketch, sf As SldWorks.Feature
    sm.AddToDB = False
    Set sketch = sm.ActiveSketch
    Set sf = sketch
    sm.InsertSketch True
    doc.ClearSelection2 True
    If Not sf.Select2(False, 0) Then Err.Raise 524, , "Cannot select sketch."
    Set boss = doc.FeatureManager.FeatureExtrusion3(True, False, False, swEndCondMidPlane, swEndCondBlind, thick / 1000#, 0#, _
       False, False, False, False, 0#, 0#, False, False, False, False, True, True, True, 0, 0#, False)
    If boss Is Nothing Then Err.Raise 525, , "Extrusion failed."
    boss.Name = "Section_" & partKey
    props = doc.MaterialPropertyValues
    props(0) = red: props(1) = green: props(2) = blue
    doc.MaterialPropertyValues = props
    doc.ViewZoomtofit2
    SaveNew root & productId & "_" & partKey & ".SLDPRT"
End Sub

Private Sub LocatePart(ByVal partKey As String, ByVal instanceID As String, ByVal data As Variant)
    currentJob = "Place " & instanceID
    Dim comp As SldWorks.Component2, loc As SldWorks.MathTransform
    Dim m(15) As Double, k As Integer, values As Variant
    Set comp = assy.AddComponent5(root & productId & "_" & partKey & ".SLDPRT", 0, "", False, "", 0#, 0#, 0#)
    If comp Is Nothing Then Err.Raise 526, , "AddComponent5 failed."
    doc.ClearSelection2 True
    If Not comp.Select4(False, Nothing, False) Then Err.Raise 527, , "Cannot select component."
    If comp.IsFixed Then assy.UnfixComponent
    For k = 0 To 11
        m(k) = CDbl(data(k))
    Next k
    m(12) = 1#
    values = m
    Set loc = mu.CreateTransform(values)
    Set comp.Transform2 = loc
    values = comp.Transform2.ArrayData
    For k = 0 To 11
        If Abs(values(k) - m(k)) > 0.0000001 Then Err.Raise 528, , "Transform readback mismatch."
    Next k
    doc.ClearSelection2 True
    If Not comp.Select4(False, Nothing, False) Then Err.Raise 529, , "Cannot fix component."
    assy.FixComponent
    doc.ClearSelection2 True
End Sub
