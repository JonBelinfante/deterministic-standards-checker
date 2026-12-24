// java-kind: library

package com.example;

import java.util.function.Function;

public class PackageQualified {
    Function<String, Integer> parser() {
        return x -> java.lang.Integer.parseInt(x);
    }
}
