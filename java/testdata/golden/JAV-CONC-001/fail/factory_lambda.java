// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class FactoryLambda {
    public ThreadFactory factory() {
        return task -> new Thread(task);
    }
}
