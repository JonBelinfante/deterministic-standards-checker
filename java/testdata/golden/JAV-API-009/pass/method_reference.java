// java-kind: library

package com.example;

import java.util.List;
import java.util.function.UnaryOperator;

public class MethodReference {
    public List<String> run(List<String> names) {
        names.replaceAll(String::toLowerCase);
        names.replaceAll(String::toUpperCase);
        UnaryOperator<String> lower = String::toLowerCase;
        return names;
    }
}
