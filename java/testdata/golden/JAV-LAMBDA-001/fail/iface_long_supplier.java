// java-kind: library

package com.example;

import java.util.function.LongSupplier;

public class IfaceLongSupplier {
    LongSupplier make() {
        return new LongSupplier() {
            @Override
            public long getAsLong() {
                return 1L;
            }
        };
    }
}
