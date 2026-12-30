// java-kind: library

package com.example;

public class OtherPackageRuntime {
    public void run(other.Runtime rt, String c) throws Exception {
        rt.exec(c);
    }
}
