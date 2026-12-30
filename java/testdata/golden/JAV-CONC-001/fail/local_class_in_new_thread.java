// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class LocalClassInNewThread implements ThreadFactory {
    @Override
    public Thread newThread(Runnable task) {
        class Maker {
            Thread make() {
                return new Thread(task);
            }
        }
        return new Maker().make();
    }
}
