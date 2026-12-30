// java-kind: library

package com.example;

import java.util.function.Function;

public class MethodReference {
    public void run(Runtime runtime) {
        Function<String, Process> start = runtime::exec;
    }
}
