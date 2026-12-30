// java-kind: library

package com.example;

import com.other.Callable;

public class OtherPackage {
    Callable<String> make() {
        return new Callable<String>() {
            @Override
            public String call() {
                return "x";
            }
        };
    }
}
