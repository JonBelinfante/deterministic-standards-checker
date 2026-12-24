// java-kind: library

package com.example;

public class TryResource {
    public void run(String c) throws Exception {
        try (Runtime rt = Runtime.getRuntime()) {
            rt.exec(c);
        }
    }
}
