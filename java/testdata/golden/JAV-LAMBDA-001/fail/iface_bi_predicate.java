// java-kind: library

package com.example;

import java.util.function.BiPredicate;

public class IfaceBiPredicate {
    BiPredicate<String, String> make() {
        return new BiPredicate<String, String>() {
            @Override
            public boolean test(String a, String b) {
                return true;
            }
        };
    }
}
