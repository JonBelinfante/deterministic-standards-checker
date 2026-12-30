// java-kind: library

package com.example;

import java.util.function.IntSupplier;

public class IfaceIntSupplier {
    IntSupplier make() {
        return new IntSupplier() {
            @Override
            public int getAsInt() {
                return 1;
            }
        };
    }
}
