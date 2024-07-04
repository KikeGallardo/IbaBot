import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import os

class MyService(win32serviceutil.ServiceFramework):
    _svc_name_ = "IbaBotService"
    _svc_display_name_ = "Bot de discord"
    _svc_description_ = "Este servicio corre el bot de discord en segundo plano."

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        import os
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                              servicemanager.PYS_SERVICE_STARTED,
                              (self._svc_name_, ''))
        self.main()

    def main(self):
        # Aquí ejecutas tu archivo Python
        os.system("python ruta/a/tu_archivo.py")

if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(MyService)
