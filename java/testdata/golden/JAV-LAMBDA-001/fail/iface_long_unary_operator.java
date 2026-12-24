// java-kind: library

package com.example;

import java.util.function.LongUnaryOperator;

public class IfaceLongUnaryOperator {
    LongUnaryOperator make() {
        return new LongUnaryOperator() {
            @Override
            public long applyAsLong(long a) {
                return a;
            }
        };
    }
}
