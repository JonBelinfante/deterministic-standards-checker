// java-kind: library

package com.example;

import java.util.concurrent.Callable;

public class IfaceCallable {
    Callable<String> make() {
        return new Callable<String>() {
            @Override
            public String call() {
                return "x";
            }
        };
    }
}
