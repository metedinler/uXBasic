' uXBasic uxmath standard module.
' This public surface is backed by the coherent uxmath.dll handle model.
' uxmathcore remains available as a separate general-purpose buffer module.

FUNCTION UXMATH_Version() AS I32
    DIM r AS I32
    r = CALL(DLL, "uxmath.dll", "uxmath_version", I32, CDECL)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecCreate(capacity AS I32) AS U64
    DIM h AS U64
    h = CALL(DLL, "uxmath.dll", "uxmath_vec_create", PTR, CDECL, "I32", capacity)
    RETURN h
END FUNCTION

FUNCTION UXMATH_VecFree(h AS U64) AS I32
    CALL(DLL, "uxmath.dll", "uxmath_vec_free", VOID, CDECL, "PTR", h)
    RETURN 1
END FUNCTION

FUNCTION UXMATH_VecPush(h AS U64, value AS F64) AS I32
    DIM r AS I32
    r = CALL(DLL, "uxmath.dll", "uxmath_vec_push", I32, CDECL, "PTR,F64", h, value)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecSet(h AS U64, index AS I32, value AS F64) AS I32
    DIM r AS I32
    r = CALL(DLL, "uxmath.dll", "uxmath_vec_set", I32, CDECL, "PTR,I32,F64", h, index, value)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecGet(h AS U64, index AS I32) AS F64
    DIM r AS F64
    r = CALL(DLL, "uxmath.dll", "uxmath_vec_get", F64, CDECL, "PTR,I32", h, index)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecCount(h AS U64) AS I32
    DIM r AS I32
    r = CALL(DLL, "uxmath.dll", "uxmath_vec_count", I32, CDECL, "PTR", h)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecClear(h AS U64) AS I32
    DIM r AS I32
    r = CALL(DLL, "uxmath.dll", "uxmath_vec_clear", I32, CDECL, "PTR", h)
    RETURN r
END FUNCTION

FUNCTION UXMATH_VecDataPtr(h AS U64) AS U64
    DIM p AS U64
    p = CALL(DLL, "uxmath.dll", "uxmath_vec_data_ptr", PTR, CDECL, "PTR", h)
    RETURN p
END FUNCTION

FUNCTION UXMATH_PolyEval(coeffs AS U64, x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_eval", F64, CDECL, "PTR,F64", coeffs, x)
END FUNCTION

FUNCTION UXMATH_PolyDerivativeEval(coeffs AS U64, x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_derivative_eval", F64, CDECL, "PTR,F64", coeffs, x)
END FUNCTION

FUNCTION UXMATH_PolyIntegralEval(coeffs AS U64, a AS F64, b AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_integral_eval", F64, CDECL, "PTR,F64,F64", coeffs, a, b)
END FUNCTION

FUNCTION UXMATH_PolyDerivativeCoeff(coeffs AS U64, outCoeffs AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_derivative_coeff", I32, CDECL, "PTR,PTR", coeffs, outCoeffs)
END FUNCTION

FUNCTION UXMATH_PolyIntegralCoeff(coeffs AS U64, outCoeffs AS U64, c0 AS F64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_integral_coeff", I32, CDECL, "PTR,PTR,F64", coeffs, outCoeffs, c0)
END FUNCTION

FUNCTION UXMATH_PolyBisection(coeffs AS U64, a AS F64, b AS F64, maxIter AS I32, tolerance AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_bisection", F64, CDECL, "PTR,F64,F64,I32,F64", coeffs, a, b, maxIter, tolerance)
END FUNCTION

FUNCTION UXMATH_PolyNewton(coeffs AS U64, x0 AS F64, maxIter AS I32, tolerance AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_poly_newton", F64, CDECL, "PTR,F64,I32,F64", coeffs, x0, maxIter, tolerance)
END FUNCTION

FUNCTION UXMATH_NumericDerivativePoly(coeffs AS U64, x AS F64, h AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_numeric_derivative_poly", F64, CDECL, "PTR,F64,F64", coeffs, x, h)
END FUNCTION

FUNCTION UXMATH_IntegratePolySimpson(coeffs AS U64, a AS F64, b AS F64, intervals AS I32) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_integrate_poly_simpson", F64, CDECL, "PTR,F64,F64,I32", coeffs, a, b, intervals)
END FUNCTION

FUNCTION UXMATH_ODE_RK4_Logistic(y0 AS F64, rate AS F64, capacity AS F64, t0 AS F64, t1 AS F64, steps AS I32) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ode_rk4_logistic", F64, CDECL, "F64,F64,F64,F64,F64,I32", y0, rate, capacity, t0, t1, steps)
END FUNCTION

FUNCTION UXMATH_ODE_Euler_Logistic(y0 AS F64, rate AS F64, capacity AS F64, t0 AS F64, t1 AS F64, steps AS I32) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ode_euler_logistic", F64, CDECL, "F64,F64,F64,F64,F64,I32", y0, rate, capacity, t0, t1, steps)
END FUNCTION

FUNCTION UXMATH_Sigmoid(x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_sigmoid", F64, CDECL, "F64", x)
END FUNCTION

FUNCTION UXMATH_DSigmoidFromOutput(y AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_dsigmoid_from_output", F64, CDECL, "F64", y)
END FUNCTION

FUNCTION UXMATH_ReLU(x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_relu", F64, CDECL, "F64", x)
END FUNCTION

FUNCTION UXMATH_DReLU(x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_drelu", F64, CDECL, "F64", x)
END FUNCTION

FUNCTION UXMATH_Tanh(x AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_tanh_act", F64, CDECL, "F64", x)
END FUNCTION

FUNCTION UXMATH_DTanhFromOutput(y AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_dtanh_from_output", F64, CDECL, "F64", y)
END FUNCTION

FUNCTION UXMATH_VecSoftmax(src AS U64, dst AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_vec_softmax", I32, CDECL, "PTR,PTR", src, dst)
END FUNCTION

FUNCTION UXMATH_MatCreate(rows AS I32, cols AS I32) AS U64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_create", PTR, CDECL, "I32,I32", rows, cols)
END FUNCTION

FUNCTION UXMATH_MatFree(matrix AS U64) AS I32
    CALL(DLL, "uxmath.dll", "uxmath_mat_free", VOID, CDECL, "PTR", matrix)
    RETURN 1
END FUNCTION

FUNCTION UXMATH_MatRows(matrix AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_rows", I32, CDECL, "PTR", matrix)
END FUNCTION

FUNCTION UXMATH_MatCols(matrix AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_cols", I32, CDECL, "PTR", matrix)
END FUNCTION

FUNCTION UXMATH_MatSet(matrix AS U64, row AS I32, col AS I32, value AS F64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_set", I32, CDECL, "PTR,I32,I32,F64", matrix, row, col, value)
END FUNCTION

FUNCTION UXMATH_MatGet(matrix AS U64, row AS I32, col AS I32) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_get", F64, CDECL, "PTR,I32,I32", matrix, row, col)
END FUNCTION

FUNCTION UXMATH_MatFill(matrix AS U64, value AS F64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_fill", I32, CDECL, "PTR,F64", matrix, value)
END FUNCTION

FUNCTION UXMATH_MatRandomUniform(matrix AS U64, lo AS F64, hi AS F64, seed AS U32) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_random_uniform", I32, CDECL, "PTR,F64,F64,U32", matrix, lo, hi, seed)
END FUNCTION

FUNCTION UXMATH_MatAdd(a AS U64, b AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_add", I32, CDECL, "PTR,PTR,PTR", a, b, output)
END FUNCTION

FUNCTION UXMATH_MatSub(a AS U64, b AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_sub", I32, CDECL, "PTR,PTR,PTR", a, b, output)
END FUNCTION

FUNCTION UXMATH_MatMul(a AS U64, b AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_mul", I32, CDECL, "PTR,PTR,PTR", a, b, output)
END FUNCTION

FUNCTION UXMATH_MatTranspose(a AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_transpose", I32, CDECL, "PTR,PTR", a, output)
END FUNCTION

FUNCTION UXMATH_MatApplySigmoid(a AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_apply_sigmoid", I32, CDECL, "PTR,PTR", a, output)
END FUNCTION

FUNCTION UXMATH_MatApplyReLU(a AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_apply_relu", I32, CDECL, "PTR,PTR", a, output)
END FUNCTION

FUNCTION UXMATH_MatVecMul(matrix AS U64, vector AS U64, output AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mat_vec_mul", I32, CDECL, "PTR,PTR,PTR", matrix, vector, output)
END FUNCTION

' ---------------------------------------------------------------------------------------------------------------
' uxmath sayi kurami, kombinatorik, tamsayi ve ondalik yardimcilari (2026-12-30; kaynak runtime_ext/uxmath/uxmath_sayi.c)
' Hata modeli: her cagridan sonra UXMATH_LastError() 0 ise sonuc gecerlidir; 1 tanim disi girdi, 2 tasma,
' 3 sinir asimi, 4 gecersiz tutamac, 5 bellek yok. Hata durumunda sonuc 0'dir. UXMATH_ErrorText(kod) aciklama verir.
' ---------------------------------------------------------------------------------------------------------------

FUNCTION UXMATH_LastError() AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_last_error", I32, CDECL)
END FUNCTION

FUNCTION UXMATH_ClearError() AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_clear_error", I32, CDECL)
END FUNCTION

FUNCTION UXMATH_ErrorText(code AS I32) AS STRING
    SELECT CASE code
    CASE 0
        RETURN "OK"
    CASE 1
        RETURN "UXMATH_DOMAIN: argument outside the function's domain"
    CASE 2
        RETURN "UXMATH_OVERFLOW: result does not fit in I64"
    CASE 3
        RETURN "UXMATH_LIMIT: argument above the supported limit"
    CASE 4
        RETURN "UXMATH_HANDLE: invalid or freed handle"
    CASE 5
        RETURN "UXMATH_MEMORY: out of memory"
    END SELECT
    RETURN "UXMATH_UNKNOWN_ERROR"
END FUNCTION

' --- ortak bolen, ortak kat ---
FUNCTION UXMATH_Gcd(a AS I64, b AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_gcd", I64, CDECL, "I64,I64", a, b)
END FUNCTION

FUNCTION UXMATH_Lcm(a AS I64, b AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_lcm", I64, CDECL, "I64,I64", a, b)
END FUNCTION

' a*x + b*y = gcd(a, b); x ve y UXMATH_ExtGcdX() / UXMATH_ExtGcdY() ile okunur
FUNCTION UXMATH_ExtGcd(a AS I64, b AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ext_gcd", I64, CDECL, "I64,I64", a, b)
END FUNCTION

FUNCTION UXMATH_ExtGcdX() AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ext_gcd_x", I64, CDECL)
END FUNCTION

FUNCTION UXMATH_ExtGcdY() AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ext_gcd_y", I64, CDECL)
END FUNCTION

' --- modular aritmetik (sonuc her zaman 0 <= r < m) ---
FUNCTION UXMATH_Mod(a AS I64, m AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mod", I64, CDECL, "I64,I64", a, m)
END FUNCTION

FUNCTION UXMATH_ModMul(a AS I64, b AS I64, m AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mod_mul", I64, CDECL, "I64,I64,I64", a, b, m)
END FUNCTION

FUNCTION UXMATH_ModPow(b AS I64, e AS I64, m AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mod_pow", I64, CDECL, "I64,I64,I64", b, e, m)
END FUNCTION

FUNCTION UXMATH_ModInverse(a AS I64, m AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mod_inverse", I64, CDECL, "I64,I64", a, m)
END FUNCTION

' x = a1 (mod m1) ve x = a2 (mod m2); ortak modul UXMATH_CrtModulus()
FUNCTION UXMATH_Crt2(a1 AS I64, m1 AS I64, a2 AS I64, m2 AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_crt2", I64, CDECL, "I64,I64,I64,I64", a1, m1, a2, m2)
END FUNCTION

FUNCTION UXMATH_CrtModulus() AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_crt_modulus", I64, CDECL)
END FUNCTION

' --- asallar ---
FUNCTION UXMATH_IsPrime(n AS I64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_is_prime", I32, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_NextPrime(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_next_prime", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_PrevPrime(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_prev_prime", I64, CDECL, "I64", n)
END FUNCTION

' n'ye kadar asal sayisi (n <= 200 000 000)
FUNCTION UXMATH_PrimeCount(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_prime_count", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_NthPrime(k AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_nth_prime", I64, CDECL, "I64", k)
END FUNCTION

' --- carpanlara ayirma: tutamac artan sirali asal + us listesi tutar ---
FUNCTION UXMATH_FactorCreate(n AS I64) AS U64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factor_create", PTR, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_FactorCount(h AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factor_count", I32, CDECL, "PTR", h)
END FUNCTION

FUNCTION UXMATH_FactorPrime(h AS U64, index AS I32) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factor_prime", I64, CDECL, "PTR,I32", h, index)
END FUNCTION

FUNCTION UXMATH_FactorExponent(h AS U64, index AS I32) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factor_exponent", I32, CDECL, "PTR,I32", h, index)
END FUNCTION

FUNCTION UXMATH_FactorFree(h AS U64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factor_free", I32, CDECL, "PTR", h)
END FUNCTION

FUNCTION UXMATH_SmallestFactor(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_smallest_factor", I64, CDECL, "I64", n)
END FUNCTION

' --- aritmetik islevler ---
FUNCTION UXMATH_EulerPhi(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_euler_phi", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_DivisorCount(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_divisor_count", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_DivisorSum(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_divisor_sum", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_Mobius(n AS I64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_mobius", I32, CDECL, "I64", n)
END FUNCTION

' --- kombinatorik ---
FUNCTION UXMATH_Factorial(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_factorial", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_Binomial(n AS I64, k AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_binomial", I64, CDECL, "I64,I64", n, k)
END FUNCTION

FUNCTION UXMATH_Permutations(n AS I64, k AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_permutations", I64, CDECL, "I64,I64", n, k)
END FUNCTION

FUNCTION UXMATH_Catalan(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_catalan", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_Fibonacci(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_fibonacci", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_Lucas(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_lucas", I64, CDECL, "I64", n)
END FUNCTION

' C(n, k) mod p, p asal (p < 2^31)
FUNCTION UXMATH_BinomialMod(n AS I64, k AS I64, p AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_binomial_mod", I64, CDECL, "I64,I64,I64", n, k, p)
END FUNCTION

' --- tamsayi yardimcilari ---
FUNCTION UXMATH_ISqrt(n AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_isqrt", I64, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_IsSquare(n AS I64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_is_square", I32, CDECL, "I64", n)
END FUNCTION

FUNCTION UXMATH_IPow(b AS I64, e AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ipow", I64, CDECL, "I64,I64", b, e)
END FUNCTION

FUNCTION UXMATH_ILog(n AS I64, base AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_ilog", I64, CDECL, "I64,I64", n, base)
END FUNCTION

FUNCTION UXMATH_DigitSum(n AS I64, base AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_digit_sum", I64, CDECL, "I64,I64", n, base)
END FUNCTION

FUNCTION UXMATH_DigitCount(n AS I64, base AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_digit_count", I64, CDECL, "I64,I64", n, base)
END FUNCTION

FUNCTION UXMATH_DigitReverse(n AS I64, base AS I64) AS I64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_digit_reverse", I64, CDECL, "I64,I64", n, base)
END FUNCTION

' --- ondalik yardimcilari ---
FUNCTION UXMATH_Clamp(x AS F64, lo AS F64, hi AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_clamp", F64, CDECL, "F64,F64,F64", x, lo, hi)
END FUNCTION

FUNCTION UXMATH_Lerp(a AS F64, b AS F64, t AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_lerp", F64, CDECL, "F64,F64,F64", a, b, t)
END FUNCTION

FUNCTION UXMATH_RoundTo(x AS F64, digits AS I32) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_round_to", F64, CDECL, "F64,I32", x, digits)
END FUNCTION

FUNCTION UXMATH_ApproxEqual(a AS F64, b AS F64, relTol AS F64, absTol AS F64) AS I32
    RETURN CALL(DLL, "uxmath.dll", "uxmath_approx_equal", I32, CDECL, "F64,F64,F64,F64", a, b, relTol, absTol)
END FUNCTION

FUNCTION UXMATH_Hypot(x AS F64, y AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_hypot", F64, CDECL, "F64,F64", x, y)
END FUNCTION

FUNCTION UXMATH_DegToRad(d AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_deg_to_rad", F64, CDECL, "F64", d)
END FUNCTION

FUNCTION UXMATH_RadToDeg(r AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_rad_to_deg", F64, CDECL, "F64", r)
END FUNCTION

FUNCTION UXMATH_FModFloor(x AS F64, m AS F64) AS F64
    RETURN CALL(DLL, "uxmath.dll", "uxmath_fmod_floor", F64, CDECL, "F64,F64", x, m)
END FUNCTION
