// java-kind: library

package com.example;

import java.util.function.DoubleBinaryOperator;

public class IfaceDoubleBinaryOperator {
    DoubleBinaryOperator make() {
        return new DoubleBinaryOperator() {
            @Override
            public double applyAsDouble(double a, double b) {
                return a;
            }
        };
    }
}
