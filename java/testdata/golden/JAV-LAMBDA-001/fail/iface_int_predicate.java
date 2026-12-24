// java-kind: library

package com.example;

import java.util.function.IntPredicate;

public class IfaceIntPredicate {
    IntPredicate make() {
        return new IntPredicate() {
            @Override
            public boolean test(int a) {
                return true;
            }
        };
    }
}
