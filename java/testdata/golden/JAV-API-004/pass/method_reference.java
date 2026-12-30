// java-kind: library

package com.example;

import java.util.function.IntConsumer;

public class MethodReference {
    public void run() {
        IntConsumer stop = System::exit;
    }
}
