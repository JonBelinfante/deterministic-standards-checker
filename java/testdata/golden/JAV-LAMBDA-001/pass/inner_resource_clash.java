// java-kind: library

package com.example;

import java.util.concurrent.Callable;

public class InnerResourceClash {
    Callable<String> make(String r) {
        return new Callable<String>() {
            @Override
            public String call() throws Exception {
                try (AutoCloseable r = null) {
                    return "x";
                }
            }
        };
    }
}
