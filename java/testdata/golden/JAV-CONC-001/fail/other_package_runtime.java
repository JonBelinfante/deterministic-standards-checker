// java-kind: library

package com.example;

import com.example.system.Runtime;

public class OtherPackageRuntime {
    public void install(Runnable task) {
        Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
