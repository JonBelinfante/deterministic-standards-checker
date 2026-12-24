// java-kind: library

package com.example;

import java.util.function.DoubleSupplier;

public class IfaceDoubleSupplier {
    DoubleSupplier make() {
        return new DoubleSupplier() {
            @Override
            public double getAsDouble() {
                return 1.0;
            }
        };
    }
}
