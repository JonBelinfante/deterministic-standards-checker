// java-kind: library

package com.example;

import java.util.function.Consumer;

public class ConstantReceiver {
    interface Printer {
        void info(String s);
    }

    private static final Printer LOGGER = null;

    Consumer<String> logger() {
        return x -> LOGGER.info(x);
    }
}
