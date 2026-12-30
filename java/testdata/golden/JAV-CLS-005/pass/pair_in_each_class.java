// java-kind: library

package com.example;

public class PairInEachClass {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }

    static class Inner {
        @Override
        public boolean equals(Object other) {
            return other != null;
        }

        @Override
        public int hashCode() {
            return 1;
        }
    }
}
