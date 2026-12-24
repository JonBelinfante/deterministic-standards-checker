// java-kind: library

package com.example;

import java.util.function.BooleanSupplier;

public class IfaceBooleanSupplier {
    BooleanSupplier make() {
        return new BooleanSupplier() {
            @Override
            public boolean getAsBoolean() {
                return true;
            }
        };
    }
}
