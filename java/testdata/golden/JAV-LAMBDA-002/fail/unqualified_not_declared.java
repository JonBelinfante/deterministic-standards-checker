// java-kind: library

package com.example;

import java.util.function.Function;

public class UnqualifiedNotDeclared {
    Function<String, String> make() {
        return x -> convert(x);
    }
}
