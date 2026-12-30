# python-kind: test
"""Whole files for the layout and digest tests, each valid Java 21."""

FIXTURES = {
    "empty": "",
    "package-and-imports": (
        "// java-kind: library\npackage a.b.c;\n\nimport java.util.List;\nimpo"
        "rt java.util.*;\n"
        "import static java.lang.Math.max;\nimport static java.lang.Math.*;\n"
        "\npublic final class A { }\n"
    ),
    "generics": (
        "import java.util.Map;\n\n"
        "class G<T extends Number & Comparable<T>, U> extends H<T> implements "
        "I<U>, J {\n"
        "    Map<String, List<List<T>>> m = new HashMap<>();\n"
        "    List<? extends T>[] arrays = new List<?>[3];\n"
        "    <X, Y extends X> Y pick(X x, Y... ys) throws E1, E2 { return ys[0"
        "]; }\n"
        "    boolean less(int a, int b) { return a < b && b >> 1 > a >>> 2 || "
        "a >= b; }\n"
        "    int shifts(int a) { a >>= 1; a >>>= 2; a <<= 3; return a; }\n"
        "}\n"
    ),
    "statements": (
        "class S {\n"
        "    void f(int n, Object o) throws Exception {\n"
        "        int a = 1, b[] = { 1, 2 };\n"
        '        var v = n > 0 ? "pos" : "neg";\n'
        "        outer:\n"
        "        for (int i = 0, j = 9; i < j; i++, j--) {\n"
        "            for (String s : names()) { if (s == null) continue outer;"
        " else if (s.isEmpty()) break outer; }\n"
        "        }\n"
        "        while (n-- > 0) { n += 2; }\n"
        "        do { n++; } while (n < 3);\n"
        "        try (var r = open(); Other q = r) { use(r, q); }\n"
        "        catch (IOException | RuntimeException e) { throw new IllegalS"
        "tateException(e); }\n"
        "        finally { close(); }\n"
        '        synchronized (this) { assert n > 0 : "n"; }\n'
        "        if (o instanceof String s && !s.isEmpty()) { return; }\n"
        "        ;\n"
        "    }\n"
        "}\n"
    ),
    "switches": (
        "class W {\n"
        "    int g(Object o, int k) {\n"
        "        switch (k) { case 1: case 2: return 1; default: break; }\n"
        "        int r = switch (k) { case 1, 2 -> 10; case 3 -> { yield 30; }"
        " default -> throw new Error(); };\n"
        "        return switch (o) {\n"
        "            case null -> 0;\n"
        "            case Integer i when i > 3 -> i;\n"
        "            case Point(int x, var y) -> x + y;\n"
        "            case String s -> s.length();\n"
        "            default -> r;\n"
        "        };\n"
        "    }\n"
        "}\n"
    ),
    "types": (
        "public sealed interface Shape permits Circle, Square { double area();"
        " }\n"
        "record Circle(double r) implements Shape { public Circle { if (r < 0)"
        " throw new Error(); }\n"
        "    public double area() { return Math.PI * r * r; } }\n"
        "non-sealed class Square implements Shape { public double area() { ret"
        "urn 1; } }\n"
        "enum Color { RED(1) { int f() { return 2; } }, GREEN(2), BLUE(3); Col"
        "or(int v) { } int f() { return 1; } }\n"
        '@interface Marker { String value() default "x"; int[] nums() default '
        "{ 1, 2 }; }\n"
    ),
    "expressions": (
        "class X {\n"
        "    Object o = (Runnable & java.io.Serializable) () -> { };\n"
        "    int c = (int) -b + (a) - c;\n"
        "    Object ref = Outer.Inner::new;\n"
        "    java.util.function.Function<String, Integer> fn = String::length;"
        "\n"
        "    Object anon = new Thread(() -> run()) { @Override public void run"
        "() { super.run(); } };\n"
        "    int[][] grid = new int[3][];\n"
        "    Object cls = int[].class;\n"
        '    String t = """\n        text "" block \\\n        end\\s\n       '
        ' """;\n'
        "    double d = 1_000.5e-3 + 0x1.8p3 + .5f + 0b1010 + 017L + 'x' + '\\"
        "n';\n"
        "    X() { this(1); }\n"
        "    X(int a) { super(); outer.new Inner(); }\n"
        "}\n"
    ),
    "comments-and-escapes": (
        "/** Javadoc.\n * @author x\n */\n// line\n/* block */ class \\u0043 {"
        " /* \\u002a/ int caf\u00e9 = 1; // tail\n"
        '    String s = "\U0001f600\\t\\u0041"; }\n'
    ),
    "line-ends-cr"
    "lf": "class A {\r\n  int x; // crlf\r\n  void f() { }\r\n}\r\n",
    "line-ends-cr": "class A {\r  int x;\r}\r",
    "annotations": (
        "@A(1) @B(x = 1, y = {2, 3}) @C public class N<@T U> {\n"
        "    @Nullable String @D [] a;\n"
        "    void f(@E N<U> this, final @F int p) { List<@G String> l; Object "
        "o = (@H String) p; }\n"
        "}\n"
    ),
}
