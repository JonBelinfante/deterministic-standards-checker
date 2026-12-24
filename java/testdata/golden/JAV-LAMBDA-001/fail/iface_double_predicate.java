// java-kind: library

package com.example;

import java.util.function.DoublePredicate;

public class IfaceDoublePredicate {
    DoublePredicate make() {
        return new DoublePredicate() {
            @Override
            public boolean test(double a) {
                return true;
            }
        };
    }
}
