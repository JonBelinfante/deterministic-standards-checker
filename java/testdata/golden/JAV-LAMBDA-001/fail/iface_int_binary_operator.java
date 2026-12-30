// java-kind: library

package com.example;

import java.util.function.IntBinaryOperator;

public class IfaceIntBinaryOperator {
    IntBinaryOperator make() {
        return new IntBinaryOperator() {
            @Override
            public int applyAsInt(int a, int b) {
                return a;
            }
        };
    }
}
