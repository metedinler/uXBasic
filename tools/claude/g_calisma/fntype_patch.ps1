param([string]$Root)
$enc = New-Object Text.UTF8Encoding $false
function Get-Nl($t) { if ($t.Contains("`r`n")) { "`r`n" } else { "`n" } }
function Fix-Nl($s, $nl) { $s.Replace("`r`n", "`n").Replace("`n", $nl) }
function Swap-Once([string]$t, [string]$o, [string]$n, [string]$label) {
    $c = ([regex]::Matches($t, [regex]::Escape($o))).Count
    if ($c -ne 1) { throw "$label eslesme $c" }
    return $t.Replace($o, $n)
}

# 1) parser_shared: ortak tur ayristirici
$p = Join-Path $Root 'src\parser\parser\parser_shared.fbs'
$t = [IO.File]::ReadAllText($p); $nl = Get-Nl $t
$fn = @'

' S-843: islev degeri turu `FUNCTION(I32, STRING) AS I32` (lambda degiskeni, parametre ve donus turu).
' Kanonik ad "FUNCTION(I32,STRING) AS I32"; ic ice islev turleri ayni bicimde yazilir.
' Donus: 1 tuketildi, 0 islev turu degil, -1 hata.
Declare Function ParserTryParseFunctionType(ByRef ps As ParseState, ByRef nameOut As String) As Integer
Private Function ParserTryParseFunctionType(ByRef ps As ParseState, ByRef nameOut As String) As Integer
    Dim tk As Token = CurToken(ps)
    If tk.kind <> "KEYWORD" OrElse UCase(tk.lexeme) <> "FUNCTION" Then Return 0
    If LookToken(ps, 1).kind <> "OP" OrElse LookToken(ps, 1).lexeme <> "(" Then Return 0
    AdvanceTok ps
    AdvanceTok ps
    Dim parts As String = ""
    If MatchOp(ps, ")") = 0 Then
        Do
            Dim part As String = ""
            Dim r As Integer = ParserTryParseFunctionType(ps, part)
            If r = -1 Then Return -1
            If r = 0 Then
                Dim pt As Token = CurToken(ps)
                If ValidateTypeToken(ps, pt) = 0 Then
                    If ps.lastError = "" Then ps.lastError = "FUNCTION type: parameter type expected"
                    Return -1
                End If
                part = CanonicalTypeNameForParser(pt.lexeme)
                AdvanceTok ps
            End If
            If parts <> "" Then parts &= ","
            parts &= part
            If MatchOp(ps, ",") = 0 Then Exit Do
        Loop
        If MatchOp(ps, ")") = 0 Then
            ps.lastError = "FUNCTION type: missing )"
            Return -1
        End If
    End If
    If MatchKeyword(ps, "AS") = 0 Then
        ps.lastError = "FUNCTION type: AS <result type> expected"
        Return -1
    End If
    Dim ret As String = ""
    Dim rr As Integer = ParserTryParseFunctionType(ps, ret)
    If rr = -1 Then Return -1
    If rr = 0 Then
        Dim rt As Token = CurToken(ps)
        If ValidateTypeToken(ps, rt) = 0 Then
            If ps.lastError = "" Then ps.lastError = "FUNCTION type: result type expected"
            Return -1
        End If
        ret = CanonicalTypeNameForParser(rt.lexeme)
        AdvanceTok ps
    End If
    nameOut = "FUNCTION(" & parts & ") AS " & ret
    Return 1
End Function
'@
$t = $t.TrimEnd() + $nl + (Fix-Nl $fn $nl) + $nl
[IO.File]::WriteAllText($p, $t, $enc); "shared tamam"

# 2) DIM tur yeri
$p = Join-Path $Root 'src\parser\parser\parser_stmt_decl_dim_redim.fbs'
$t = [IO.File]::ReadAllText($p); $nl = Get-Nl $t
$o = Fix-Nl @'
Private Function ParseDeclaratorTypeRef(ByRef ps As ParseState, ByRef ownerLabel As String) As Integer
    Dim dtTok As Token
    dtTok = CurToken(ps)
'@ $nl
$n = $o + $nl + (Fix-Nl @'
    Dim fnTypeName As String = ""
    Dim fnTypeR As Integer = ParserTryParseFunctionType(ps, fnTypeName)
    If fnTypeR = -1 Then Return -1
    If fnTypeR = 1 Then Return MakeNodeFromToken(ps, "TYPE_REF", fnTypeName, "", dtTok)
'@ $nl)
$t = Swap-Once $t $o $n 'dim'
[IO.File]::WriteAllText($p, $t, $enc); "dim tamam"

# 3) parametre + donus turu
$p = Join-Path $Root 'src\parser\parser\parser_stmt_decl_proc.fbs'
$t = [IO.File]::ReadAllText($p); $nl = Get-Nl $t
$o = Fix-Nl @'
    If MatchKeyword(ps, "AS") Then
        Dim typeTok As Token
        typeTok = CurToken(ps)
        If ValidateTypeToken(ps, typeTok) = 0 Then
            If ps.lastError = "" Then ps.lastError = "parameter type expected"
'@ $nl
$n = Fix-Nl @'
    If MatchKeyword(ps, "AS") Then
        Dim pfnName As String = ""
        Dim pfnR As Integer = ParserTryParseFunctionType(ps, pfnName)
        If pfnR = -1 Then Return -1
        If pfnR = 1 Then
            Dim pfnNode As Integer = MakeNodeFromToken(ps, "TYPE_REF", pfnName, "", identTok)
            ASTAddChild ps.ast, paramNode, pfnNode
            ps.ast.nodes(paramNode).typeName = pfnName
        Else
        Dim typeTok As Token
        typeTok = CurToken(ps)
        If ValidateTypeToken(ps, typeTok) = 0 Then
            If ps.lastError = "" Then ps.lastError = "parameter type expected"
'@ $nl
$t = Swap-Once $t $o $n 'param bas'
$o = Fix-Nl @'
        ps.ast.nodes(paramNode).typeName = canonicalParamType
    End If

'@ $nl
$n = Fix-Nl @'
        ps.ast.nodes(paramNode).typeName = canonicalParamType
        End If
    End If

'@ $nl
$t = Swap-Once $t $o $n 'param son'
$o = Fix-Nl @'
        ps.lastError = "FUNCTION: missing AS return type"
        Return -1
    End If

    Dim retTok As Token
'@ $nl
$n = Fix-Nl @'
        ps.lastError = "FUNCTION: missing AS return type"
        Return -1
    End If

    Dim rfnName As String = ""
    Dim rfnR As Integer = ParserTryParseFunctionType(ps, rfnName)
    If rfnR = -1 Then Return -1
    If rfnR = 1 Then
        ASTAddChild ps.ast, fnNode, MakeNodeFromToken(ps, "RETURN_TYPE", rfnName, "", CurToken(ps))
        GoTo UXB_FN_RET_DONE
    End If
    Dim retTok As Token
'@ $nl
$t = Swap-Once $t $o $n 'donus bas'
$o = Fix-Nl @'
    ASTAddChild ps.ast, fnNode, retNode

    If ParseRoutineContractClauses(ps, fnNode) = 0 Then Return -1
'@ $nl
$n = Fix-Nl @'
    ASTAddChild ps.ast, fnNode, retNode
UXB_FN_RET_DONE:
    If ParseRoutineContractClauses(ps, fnNode) = 0 Then Return -1
'@ $nl
$t = Swap-Once $t $o $n 'donus son'
[IO.File]::WriteAllText($p, $t, $enc); "proc tamam"
