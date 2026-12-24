// java-kind: library

package com.example;

public class NestedConstructorNotOuter {
    private int x;

    public int x() {
        return x;
    }

    public static class Inner {
        private final int x;

        public Inner(int x) {
            this.x = x;
        }
    }
}
