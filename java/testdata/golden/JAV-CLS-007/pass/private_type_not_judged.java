// java-kind: library

package com.example;

public class PrivateTypeNotJudged {
    private static class Hidden {}

    private interface HiddenApi {}

    private enum HiddenKind { ONE }

    private record HiddenPair(int first, int second) {}
}
