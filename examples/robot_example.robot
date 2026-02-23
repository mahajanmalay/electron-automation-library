*** Settings ***
Documentation     Robot Framework test suite for the sample Electron app.
...               Uses the ElectronLibrary from the electron-automation package.
...
...               Prerequisites:
...               1.  pip install electron-automation
...               2.  cd examples/sample_electron_app && npm install
...               3.  ChromeDriver matching your Electron Chromium version on PATH
...
...               Run:
...               robot --outputdir results examples/robot_example.robot

Library           electron_automation.ElectronLibrary
...               electron_binary=node_modules/.bin/electron
...               app_path=${APP_PATH}
...               remote_debugging_port=9222
...               start_timeout=30
...               implicit_wait=10

Suite Setup       Open Electron App
Suite Teardown    Close Electron App

*** Variables ***
${APP_PATH}       ${CURDIR}/sample_electron_app

*** Test Cases ***

Verify App Loads With Correct Title
    [Documentation]    The Electron app window title should be "Electron Demo App".
    ${title}=    Get Window Title
    Should Be Equal    ${title}    Electron Demo App

Verify Heading Is Visible
    [Documentation]    The main heading should be visible on startup.
    Element Should Be Visible    css:h1
    Element Should Contain Text    css:h1    Electron Demo App

Enter Name And Verify Greeting
    [Documentation]    Typing a name and clicking Greet should show the greeting.
    Input Text    id:name-input    Robot Framework
    Click Element    id:greet-btn
    Wait For Element    id:greeting-result    timeout=5
    Element Should Contain Text    id:greeting-result    Hello, Robot Framework!

Clear Input And Verify Placeholder
    [Documentation]    After clearing, the greeting result should reset.
    Clear Element Text    id:name-input
    Click Element    id:greet-btn
    Wait For Element To Contain Text    id:greeting-result    Please enter your name

Get Page Title Via JavaScript
    [Documentation]    Execute JavaScript to verify document.title.
    ${title}=    Execute Javascript    return document.title;
    Should Be Equal    ${title}    Electron Demo App

Take A Screenshot
    [Documentation]    Screenshot should be saved without errors.
    ${path}=    Take Screenshot    filename=robot_screenshot    directory=screenshots
    Should Not Be Empty    ${path}

Get Page Source Contains HTML
    [Documentation]    Page source should contain expected HTML elements.
    ${source}=    Get Page Source
    Should Contain    ${source}    <h1>

Resize Window And Verify
    [Documentation]    Window can be resized without errors.
    Set Window Size    1280    720
    Maximize Window
