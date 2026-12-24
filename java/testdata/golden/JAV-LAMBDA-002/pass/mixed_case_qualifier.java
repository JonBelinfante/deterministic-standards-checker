// java-kind: library

package com.example;

import java.util.function.Function;

public class MixedCaseQualifier {
    interface Maker {
        String make(String s);
    }

    static Maker inner;

    Function<String, String> maker() {
        return x -> MixedCaseQualifier.inner.make(x);
    }
}
