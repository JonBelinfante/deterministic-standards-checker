// java-kind: test

package com.example;

@Disabled
public class BareEverywhereTest {
    @Disabled
    private int count;

    @Disabled
    public void run() {
    }

    @Ignore
    static class Inner {
    }
}
