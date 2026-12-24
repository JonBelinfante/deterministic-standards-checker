// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class NewQualifiedLowerCase {
    Function<List<String>, java.util.ArrayList<String>> copier() {
        return x -> new java.util.ArrayList<>(x);
    }
}
