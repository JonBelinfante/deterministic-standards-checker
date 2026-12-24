// java-kind: library

package com.example;

import java.util.function.IntUnaryOperator;

public class IfaceIntUnaryOperator {
    IntUnaryOperator make() {
        return new IntUnaryOperator() {
            @Override
            public int applyAsInt(int a) {
                return a;
            }
        };
    }
}
