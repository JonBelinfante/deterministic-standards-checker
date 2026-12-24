// java-kind: library

package com.example;

import java.util.function.LongPredicate;

public class IfaceLongPredicate {
    LongPredicate make() {
        return new LongPredicate() {
            @Override
            public boolean test(long a) {
                return true;
            }
        };
    }
}
