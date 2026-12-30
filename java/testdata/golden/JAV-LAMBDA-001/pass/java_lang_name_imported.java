// java-kind: library

package com.example;

import com.other.Runnable;

public class JavaLangNameImported {
    Runnable make() {
        return new Runnable() {
            @Override
            public void run() {
            }
        };
    }
}
