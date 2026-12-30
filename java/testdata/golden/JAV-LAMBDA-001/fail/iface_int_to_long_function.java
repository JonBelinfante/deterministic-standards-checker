// java-kind: library

package com.example;

import java.util.function.IntToLongFunction;

public class IfaceIntToLongFunction {
    IntToLongFunction make() {
        return new IntToLongFunction() {
            @Override
            public long applyAsLong(int a) {
                return 1L;
            }
        };
    }
}
