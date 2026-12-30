// java-kind: library

package com.example;

import java.util.function.Function;

public class QualifiedByJdkName {
    Function.Supplier<String> make() {
        return new Function.Supplier<String>() {
            @Override
            public String get() {
                return "x";
            }
        };
    }
}
