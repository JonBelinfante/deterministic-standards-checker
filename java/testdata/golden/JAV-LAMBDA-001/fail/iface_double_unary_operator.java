// java-kind: library

package com.example;

import java.util.function.DoubleUnaryOperator;

public class IfaceDoubleUnaryOperator {
    DoubleUnaryOperator make() {
        return new DoubleUnaryOperator() {
            @Override
            public double applyAsDouble(double a) {
                return a;
            }
        };
    }
}
