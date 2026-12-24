// java-kind: library

package com.example;

public class TypeMethodThreeParams {
    interface Maker {
        Triple make(int a, int b, int c);
    }

    record Triple(int a, int b, int c) {
        static Triple of(int a, int b, int c) {
            return new Triple(a, b, c);
        }
    }

    Maker maker() {
        return (a, b, c) -> Triple.of(a, b, c);
    }
}
