// java-kind: library

package com.example;

import java.util.function.Predicate;

public class IfacePredicate {
    Predicate<String> make() {
        return new Predicate<String>() {
            @Override
            public boolean test(String a) {
                return true;
            }
        };
    }
}
