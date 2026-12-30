// java-kind: library

package com.example;

import com.example.system.Runtime;

public class QualifiedRuntimeOtherImport {
    public void install(Runnable task) {
        java.lang.Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
