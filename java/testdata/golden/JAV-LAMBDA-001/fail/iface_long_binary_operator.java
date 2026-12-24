// java-kind: library

package com.example;

import java.util.function.LongBinaryOperator;

public class IfaceLongBinaryOperator {
    LongBinaryOperator make() {
        return new LongBinaryOperator() {
            @Override
            public long applyAsLong(long a, long b) {
                return a;
            }
        };
    }
}
