// java-kind: library

package com.example;

import java.util.function.Function;

public class QualifiedType {
    static class Inner {
        static String make(String s) {
            return s;
        }
    }

    Function<String, String> maker() {
        return x -> QualifiedType.Inner.make(x);
    }
}
