// java-kind: test

package com.example;

@Disabled("ABC-123: fails on the build server")
public class HasReasonTest {
    @Disabled("ABC-124: waits for the new fixture")
    public void run() {
    }
}
