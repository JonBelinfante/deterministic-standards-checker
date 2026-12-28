// java-kind: test

package com.example;

public class IgnoreWithReasonTest {
    @Ignore("ABC-125: broken on Windows")
    public void run() {
    }
}
