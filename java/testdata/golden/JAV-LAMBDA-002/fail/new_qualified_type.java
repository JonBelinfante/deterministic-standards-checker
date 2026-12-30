// java-kind: library

package com.example;

import java.util.function.Function;

public class NewQualifiedType {
    static class Inner {
        Inner(String s) {
        }
    }

    Function<String, Inner> maker() {
        return x -> new NewQualifiedType.Inner(x);
    }
}
