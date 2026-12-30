// java-kind: library

package com.example;

public class NestedConstructorNotElsewhere {
    private int x = 0;

    public int x() {
        return x;
    }

    public static class Inner {
        private int x;

        public Inner(int x) {
            this.x = x;
        }
    }
}
