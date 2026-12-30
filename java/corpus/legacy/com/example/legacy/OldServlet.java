// java-kind: library
// A library with a servlet that greets a visitor, in the style of older Java.

package com.example.legacy;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import javax.servlet.ServletException;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;

/**
 * Greets a visitor by name.
 */
public class OldServlet extends HttpServlet {

  private static final long serialVersionUID = 1l;

  /**
   * Writes a greeting for the name in the request.
   *
   * @param request the request, with an optional name parameter
   * @param response the response to write to
   * @throws ServletException if the servlet cannot answer
   * @throws IOException if the answer cannot be written
   */
  public void doGet(HttpServletRequest request, HttpServletResponse response)
      throws ServletException, IOException {
    String name = request.getParameter("name");
    if (name == null || name == "") {
      name = "world";
    }
    StringBuffer page = new StringBuffer();
    page.append("<html><body>Hello, ").append(name).append("</body></html>");
    response.getWriter().println(page.toString());
  }

  /**
   * Reads the first line of the body of a request.
   *
   * @param request the request
   * @return the first line, or null if there is none
   * @throws IOException if the body cannot be read
   */
  protected String readFirstLine(HttpServletRequest request) throws IOException {
    InputStream body = request.getInputStream();
    BufferedReader reader = new BufferedReader(new InputStreamReader(body));
    try {
      return reader.readLine();
    } finally {
      reader.close();
    }
  }
}
