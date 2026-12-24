// java-kind: library

package com.example;

import java.util.function.Consumer;

public class SystemOutPrintln {
    Consumer<String> printer() {
        return x -> System.out.println(x);
    }
}
