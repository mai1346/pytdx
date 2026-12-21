# coding=utf-8

#
# Just for practising
#


import datetime
import os
import random
import socket
import sys
import threading

import pandas as pd
from pytdx.base_socket_client import BaseSocketClient, update_last_ack_time
from pytdx.heartbeat import HqHeartBeatThread
from pytdx.log import DEBUG, log
from pytdx.params import TDXParams
from pytdx.parser.get_block_info import (GetBlockInfo, GetBlockInfoMeta,
                                         get_and_parse_block_info)
from pytdx.parser.get_company_info_category import GetCompanyInfoCategory
from pytdx.parser.get_company_info_content import GetCompanyInfoContent
from pytdx.parser.get_finance_info import GetFinanceInfo
from pytdx.parser.get_history_minute_time_data import GetHistoryMinuteTimeData
from pytdx.parser.get_history_transaction_data import GetHistoryTransactionData
from pytdx.parser.get_index_bars import GetIndexBarsCmd
from pytdx.parser.get_minute_time_data import GetMinuteTimeData
from pytdx.parser.get_security_bars import GetSecurityBarsCmd
from pytdx.parser.get_security_count import GetSecurityCountCmd
from pytdx.parser.get_security_list import GetSecurityList
from pytdx.parser.get_security_index_list import GetSecurityIndexList
from pytdx.parser.get_security_quotes import GetSecurityQuotesCmd
from pytdx.parser.get_transaction_data import GetTransactionData
from pytdx.parser.get_xdxr_info import GetXdXrInfo
from pytdx.parser.get_report_file import GetReportFile
from pytdx.parser.get_call_auction import GetCallAuctionCmd
from pytdx.parser.get_money_flow import GetMoneyFlowCmd
from pytdx.parser.get_delisted_bars import GetDelistedBarsCmd
from pytdx.parser.get_category_quotes import GetCategoryQuotesCmd
from pytdx.parser.get_snapshots import GetSnapshotsCmd
from pytdx.parser.get_special_limits import GetSpecialLimitsCmd
from pytdx.parser.get_history_ticks import GetHistoryTicksCmd
from pytdx.parser.get_security_list_ex import GetSecurityListExCmd
from pytdx.parser.get_intraday_aux import GetIntradayAuxCmd
from pytdx.parser.get_sparkline import GetSparklineCmd
from pytdx.parser.get_recent_intraday import GetRecentIntradayCmd
from pytdx.parser.setup_commands import SetupCmd1, SetupCmd2
from pytdx.util import get_real_trade_date, trade_date_sse
try:
    # Python 3
    from collections.abc import Iterable
except ImportError:
    # Python 2.7
    from collections import Iterable

if __name__ == '__main__':
    sys.path.append(os.path.dirname(
        os.path.dirname(os.path.realpath(__file__))))


class TdxHq_API(BaseSocketClient):

    def setup(self):
        SetupCmd1(self.client).call_api()
        SetupCmd2(self.client).call_api()
        # 注意: 不能再发送 SetupCmd3 (0x0fdb 旧厂商认证)。
        # 2026 新协议服务器收到该命令后会把会话降级,
        # 之后 0x053e(实时行情) / 0x052d(K线) 等行情类命令一律返回空数据,
        # 而 0x0450(证券列表) / 0x0010(财务) 等静态命令仍正常, 极难排查。

    # API List

    # Notice：，如果一个股票当天停牌，那天的K线还是能取到，成交量为0
    @update_last_ack_time
    def get_security_bars(self, category, market, code, start, count, adjust=0, anchor_date=0):
        cmd = GetSecurityBarsCmd(self.client, lock=self.lock)
        cmd.setParams(category, market, code, start, count, adjust, anchor_date)
        return cmd.call_api()

    @update_last_ack_time
    def get_index_bars(self, category, market, code, start, count, adjust=0, anchor_date=0):
        cmd = GetIndexBarsCmd(self.client, lock=self.lock)
        cmd.setParams(category, market, code, start, count, adjust, anchor_date)
        return cmd.call_api()

    @update_last_ack_time
    def get_security_quotes(self, all_stock, code=None):
        """
        支持三种形式的参数
        get_security_quotes(market, code )
        get_security_quotes((market, code))
        get_security_quotes([(market1, code1), (market2, code2)] )
        :param all_stock （market, code) 的数组
        :param code{optional} code to query
        :return:
        """

        if code is not None:
            all_stock = [(all_stock, code)]
        elif (isinstance(all_stock, list) or isinstance(all_stock, tuple))\
                and len(all_stock) == 2 and type(all_stock[0]) is int:
            all_stock = [all_stock]

        cmd = GetSecurityQuotesCmd(self.client, lock=self.lock)
        cmd.setParams(all_stock)
        return cmd.call_api()

    @update_last_ack_time
    def get_security_count(self, market):
        cmd = GetSecurityCountCmd(self.client, lock=self.lock)
        cmd.setParams(market)
        return cmd.call_api()

    @update_last_ack_time
    def get_security_list(self, market, start):
        cmd = GetSecurityList(self.client, lock=self.lock)
        cmd.setParams(market, start)
        return cmd.call_api()

    @update_last_ack_time
    def get_security_index_list(self, market, start):
        cmd = GetSecurityIndexList(self.client, lock=self.lock)
        cmd.setParams(market, start)
        return cmd.call_api()

    @update_last_ack_time
    def get_minute_time_data(self, market, code):
        cmd = GetMinuteTimeData(self.client, lock=self.lock)
        cmd.setParams(market, code)
        return cmd.call_api()

    @update_last_ack_time
    def get_history_minute_time_data(self, market, code, date):
        cmd = GetHistoryMinuteTimeData(self.client, lock=self.lock)
        cmd.setParams(market, code, date)
        return cmd.call_api()

    @update_last_ack_time
    def get_transaction_data(self, market, code, start, count):
        cmd = GetTransactionData(self.client, lock=self.lock)
        cmd.setParams(market, code, start, count)
        return cmd.call_api()

    @update_last_ack_time
    def get_history_transaction_data(self, market, code, start, count, date):
        cmd = GetHistoryTransactionData(self.client, lock=self.lock)
        cmd.setParams(market, code, start, count, date)
        return cmd.call_api()

    @update_last_ack_time
    def get_company_info_category(self, market, code):
        cmd = GetCompanyInfoCategory(self.client, lock=self.lock)
        cmd.setParams(market, code)
        return cmd.call_api()

    @update_last_ack_time
    def get_company_info_content(self, market, code, filename, start, length):
        cmd = GetCompanyInfoContent(self.client, lock=self.lock)
        cmd.setParams(market, code, filename, start, length)
        return cmd.call_api()

    @update_last_ack_time
    def get_xdxr_info(self, market, code):
        cmd = GetXdXrInfo(self.client, lock=self.lock)
        cmd.setParams(market, code)
        return cmd.call_api()

    @update_last_ack_time
    def get_finance_info(self, market, code):
        cmd = GetFinanceInfo(self.client, lock=self.lock)
        cmd.setParams(market, code)
        return cmd.call_api()

    # ---- 扩展命令 (参考 eltdx 协议实现) ----

    @update_last_ack_time
    def get_call_auction(self, market, code, date=0, selector=3, start=0, limit=500):
        """集合竞价过程快照, date=0 当日, date=YYYYMMDD 历史"""
        cmd = GetCallAuctionCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, date, selector, start, limit)
        return cmd.call_api()

    @update_last_ack_time
    def get_money_flow(self, market, code):
        """个股资金流向日数据(主力/超大单/大单/中单/小单净额)"""
        cmd = GetMoneyFlowCmd(self.client, lock=self.lock)
        cmd.setParams(market, code)
        return cmd.call_api()

    @update_last_ack_time
    def get_delisted_bars(self, market, code, start=0, count=20):
        """退市股票不复权日线"""
        cmd = GetDelistedBarsCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, start, count)
        return cmd.call_api()

    @update_last_ack_time
    def get_category_quotes(self, category, start=0, count=80, sort_type=0,
                            ascending=False, sort_reverse=None, filter_raw=0):
        """按市场/板块分页返回行情列表(可服务端排序), category 可传 '沪深a股' 或数字"""
        cmd = GetCategoryQuotesCmd(self.client, lock=self.lock)
        cmd.setParams(category, start, count, sort_type, ascending, sort_reverse, filter_raw)
        return cmd.call_api()

    @update_last_ack_time
    def get_snapshots(self, all_stock):
        """批量行情快照(轻量, 仅买一/卖一), 参数同 get_security_quotes"""
        cmd = GetSnapshotsCmd(self.client, lock=self.lock)
        cmd.setParams(all_stock)
        return cmd.call_api()

    @update_last_ack_time
    def get_special_limits(self, start=0):
        """特殊品种涨跌停限制表"""
        cmd = GetSpecialLimitsCmd(self.client, lock=self.lock)
        cmd.setParams(start)
        return cmd.call_api()

    @update_last_ack_time
    def get_history_ticks(self, market, code, date, start=0, count=900):
        """历史成交明细增强分页(0x0fc6), 比 get_history_transaction_data 字段更丰富"""
        cmd = GetHistoryTicksCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, date, start, count)
        return cmd.call_api()

    @update_last_ack_time
    def get_security_list_ex(self, market, start=0, limit=1600):
        """代码表分页(0x044d, 含名称/精度/昨收), 比 get_security_list 字段更丰富"""
        cmd = GetSecurityListExCmd(self.client, lock=self.lock)
        cmd.setParams(market, start, limit)
        return cmd.call_api()

    @update_last_ack_time
    def get_intraday_aux(self, market, code, kind=0):
        """分时副图(0x051b), kind=0 买卖力道, kind=11 成交对比"""
        cmd = GetIntradayAuxCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, kind)
        return cmd.call_api()

    @update_last_ack_time
    def get_sparkline(self, market, code, selector=1, window=20):
        """小走势图(0x0fd1), 单标的小型价格走势序列"""
        cmd = GetSparklineCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, selector, window)
        return cmd.call_api()

    @update_last_ack_time
    def get_recent_intraday(self, market, code, date):
        """近期历史分时(0x0feb), date 为 YYYYMMDD 整数或 (year,month,day)"""
        cmd = GetRecentIntradayCmd(self.client, lock=self.lock)
        cmd.setParams(market, code, date)
        return cmd.call_api()

    @update_last_ack_time
    def get_block_info_meta(self, blockfile):
        cmd = GetBlockInfoMeta(self.client, lock=self.lock)
        cmd.setParams(blockfile)
        return cmd.call_api()

    @update_last_ack_time
    def get_block_info(self, blockfile, start, size):
        cmd = GetBlockInfo(self.client, lock=self.lock)
        cmd.setParams(blockfile, start, size)
        return cmd.call_api()

    def get_and_parse_block_info(self, blockfile):
        return get_and_parse_block_info(self, blockfile)

    @update_last_ack_time
    def get_report_file(self, filename, offset):
        cmd = GetReportFile(self.client, lock=self.lock)
        cmd.setParams(filename, offset)
        return cmd.call_api()

    def get_report_file_by_size(self, filename, filesize=0, reporthook=None):
        """
        Download file from proxy server

        :param filename the filename to download
        :param filesize the filesize to download , if you do not known the actually filesize, leave this value 0
        """
        filecontent = bytearray(filesize)
        current_downloaded_size = 0
        get_zero_length_package_times = 0
        while current_downloaded_size < filesize or filesize == 0:
            response = self.get_report_file(filename, current_downloaded_size)
            if response["chunksize"] > 0:
                current_downloaded_size = current_downloaded_size + \
                    response["chunksize"]
                filecontent.extend(response["chunkdata"])
                if reporthook is not None:
                    reporthook(current_downloaded_size,filesize)
            else:
                get_zero_length_package_times = get_zero_length_package_times + 1
                if filesize == 0:
                    break
                elif get_zero_length_package_times > 2:
                    break

        return filecontent

    def do_heartbeat(self):
        self.get_security_count(random.randint(0, 1))

    def get_k_data(self, code, start_date, end_date):
        # 具体详情参见 https://github.com/rainx/pytdx/issues/5
        # 具体详情参见 https://github.com/rainx/pytdx/issues/21
        def __select_market_code(code):
            code = str(code)
            if code[0] in ['5', '6', '9'] or code[:3] in ["009", "126", "110", "201", "202", "203", "204"]:
                return 1
            return 0
        # 新版一劳永逸偷懒写法zzz
        market_code = 1 if str(code)[0] == '6' else 0
        # https://github.com/rainx/pytdx/issues/33
        # 0 - 深圳， 1 - 上海

        data = pd.concat([self.to_df(self.get_security_bars(9, __select_market_code(
            code), code, (9 - i) * 800, 800)) for i in range(10)], axis=0)

        data = data.assign(date=data['datetime'].apply(lambda x: str(x)[0:10])).assign(code=str(code))\
            .set_index('date', drop=False, inplace=False)\
            .drop(['year', 'month', 'day', 'hour', 'minute', 'datetime'], axis=1)[start_date:end_date]
        return data.assign(date=data['date'].apply(lambda x: str(x)[0:10]))


if __name__ == '__main__':
    import pprint

    api = TdxHq_API()
    if api.connect('101.227.73.20', 7709):
        log.info("获取股票行情")
        stocks = api.get_security_quotes([(0, "000001"), (1, "600300")])
        pprint.pprint(stocks)
        log.info("获取k线")
        data = api.get_security_bars(9, 0, '000001', 4, 3)
        pprint.pprint(data)
        log.info("获取 深市 股票数量")
        pprint.pprint(api.get_security_count(0))
        log.info("获取股票列表")
        stocks = api.get_security_list(1, 255)
        pprint.pprint(stocks)
        log.info("获取指数k线")
        data = api.get_index_bars(9, 1, '000001', 1, 2)
        pprint.pprint(data)
        log.info("查询分时行情")
        data = api.get_minute_time_data(TDXParams.MARKET_SH, '600300')
        pprint.pprint(data)
        log.info("查询历史分时行情")
        data = api.get_history_minute_time_data(
            TDXParams.MARKET_SH, '600300', 20161209)
        pprint.pprint(data)
        log.info("查询分时成交")
        data = api.get_transaction_data(TDXParams.MARKET_SZ, '000001', 0, 30)
        pprint.pprint(data)
        log.info("查询历史分时成交")
        data = api.get_history_transaction_data(
            TDXParams.MARKET_SZ, '000001', 0, 10, 20170209)
        pprint.pprint(data)
        log.info("查询公司信息目录")
        data = api.get_company_info_category(TDXParams.MARKET_SZ, '000001')
        pprint.pprint(data)
        log.info("读取公司信息-最新提示")
        data = api.get_company_info_content(0, '000001', '000001.txt', 0, 10)
        pprint.pprint(data)
        log.info("读取除权除息信息")
        data = api.get_xdxr_info(1, '600300')
        pprint.pprint(data)
        log.info("读取财务信息")
        data = api.get_finance_info(0, '000001')
        pprint.pprint(data)
        log.info("日线级别k线获取函数")
        data = api.get_k_data('000001', '2017-07-01', '2017-07-10')
        pprint.pprint(data)

        api.disconnect()
