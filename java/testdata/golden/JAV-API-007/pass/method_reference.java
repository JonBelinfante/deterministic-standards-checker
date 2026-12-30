// java-kind: library

package com.example;

import java.util.List;

public class MethodReference {
    public void run(List<String> lines) {
        lines.forEach(System.out::println);
        lines.forEach(System.err::println);
    }
}
