// java-kind: library

package com.example;

public class SameMethodNameInTwoTypes {
    private void reset() {}

    static class Inner {
        private void reset() {}
    }
}
